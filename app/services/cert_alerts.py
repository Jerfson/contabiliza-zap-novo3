"""A1 Certificate expiration monitoring and automated milestone alerts."""

from __future__ import annotations

import re
import sqlite3
from datetime import date, datetime, timezone
from typing import Any

from app.core.errors import AppError
from app.services.dispatcher import (
    apply_evolution_batch_delay,
    dispatch_single_message,
    get_competence_strings,
    utc_now_iso,
)
from app.services.provider import LocalWhatsappProvider
from app.services.settings import get_raw_settings
from app.services.templates import render_template

VALID_ALERT_DAYS = (15, 30, 60)
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def normalize_alert_days(days: Any) -> int:
    """Clamp alert window to supported values (15, 30, 60), defaulting to 30."""
    try:
        n = int(days)
    except (TypeError, ValueError):
        return 30
    return n if n in VALID_ALERT_DAYS else 30


def _ref_date_only(reference_date: datetime | date | str | None) -> date:
    if reference_date is None:
        return datetime.now(timezone.utc).date()
    if isinstance(reference_date, datetime):
        return reference_date.date()
    if isinstance(reference_date, date):
        return reference_date
    return datetime.fromisoformat(str(reference_date).replace("Z", "+00:00")).date()


def _get_renewal_template(db: sqlite3.Connection) -> dict[str, Any]:
    row = db.execute("SELECT * FROM templates WHERE title = ?", ("Renovação de Certificado A1",)).fetchone()
    if row:
        return dict(row)
    return {
        "id": None,
        "body": "Olá {{nome}}, o Certificado Digital A1 da {{empresa}} vence em {{vencimento}}. Vamos providenciar a renovação?",
    }


def get_expiring_certificates(
    db: sqlite3.Connection,
    *,
    days: int = 30,
    reference_date: datetime | date | str | None = None,
) -> list[dict[str, Any]]:
    """List active clients with A1 certificate expired or expiring within window."""
    window_days = normalize_alert_days(days)
    ref_day = _ref_date_only(reference_date)

    rows = db.execute(
        """
        SELECT id, name, company, document, whatsapp, email, cert_valid_until
        FROM clients
        WHERE active = 1 AND cert_valid_until != ''
        """
    ).fetchall()

    alerts: list[dict[str, Any]] = []
    for row in rows:
        valid_until = row["cert_valid_until"]
        if not _DATE_RE.match(valid_until):
            continue
        try:
            exp_day = date.fromisoformat(valid_until)
        except ValueError:
            continue

        days_remaining = (exp_day - ref_day).days
        if days_remaining > window_days:
            continue

        if days_remaining < 0:
            urgency = "vencido"
        elif days_remaining <= 7:
            urgency = "critico"
        else:
            urgency = "atencao"

        alerts.append(
            {
                "id": row["id"],
                "name": row["name"],
                "company": row["company"],
                "document": row["document"],
                "whatsapp": row["whatsapp"],
                "email": row["email"] or "",
                "cert_valid_until": valid_until,
                "daysRemaining": days_remaining,
                "urgency": urgency,
            }
        )

    alerts.sort(key=lambda item: item["daysRemaining"])
    return alerts


async def send_certificate_renewal_reminder(
    db: sqlite3.Connection,
    provider: Any = None,
    *,
    client_ids: list[int] | None = None,
    days: int = 30,
    reference_date: datetime | date | str | None = None,
    email_provider: Any = None,
) -> dict[str, Any]:
    """Send A1 certificate renewal reminders for selected or all expiring clients."""
    active_provider = provider or LocalWhatsappProvider()
    alerts = get_expiring_certificates(db, days=days, reference_date=reference_date)
    if client_ids:
        allowed = {int(cid) for cid in client_ids}
        target_alerts = [a for a in alerts if a["id"] in allowed]
    else:
        target_alerts = alerts

    if not target_alerts:
        raise AppError("Nenhum cliente em alerta selecionado para renovação.", 400)

    tpl = _get_renewal_template(db)
    comp = get_competence_strings(reference_date)
    comp_key = comp["competence_key"]
    comp_display = comp["competence_display"]

    sent = 0
    failed = 0
    logs: list[dict[str, Any]] = []

    for idx, item in enumerate(target_alerts):
        await apply_evolution_batch_delay(active_provider, idx)
        yyyy, mm, dd = item["cert_valid_until"].split("-")
        vencimento_br = f"{dd}/{mm}/{yyyy}"
        text = render_template(
            tpl["body"],
            {
                "nome": item["name"],
                "empresa": item["company"] or item["name"],
                "competencia": comp_display,
                "vencimento": vencimento_br,
                "tipo": "Certificado Digital A1",
            },
        )["text"]

        ok, entry = await dispatch_single_message(
            db,
            provider=active_provider,
            email_provider=email_provider,
            rule_id=None,
            client=item,
            template_id=tpl["id"],
            category="aviso",
            competence_key=comp_key,
            text=text,
            email_subject="Renovação de Certificado Digital A1",
            include_rendered=True,
        )
        if ok:
            sent += 1
        else:
            failed += 1
        logs.append(entry)

    return {"sent": sent, "failed": failed, "total": len(target_alerts), "logs": logs}


async def process_certificate_alerts(
    db: sqlite3.Connection,
    provider: Any = None,
    *,
    reference_date: datetime | date | str | None = None,
    force: bool = False,
    email_provider: Any = None,
) -> dict[str, Any]:
    """Process automatic A1 certificate alerts by configurable milestones with idempotency."""
    cfg = get_raw_settings(db)
    if not cfg["cert_auto_enabled"] and not force:
        return {"skippedDisabled": True, "sent": 0, "skipped": 0, "failed": 0, "logs": []}

    active_provider = provider or LocalWhatsappProvider()
    milestones = set(cfg["cert_auto_milestones"])
    comp = get_competence_strings(reference_date)
    comp_key = comp["competence_key"]
    comp_display = comp["competence_display"]
    ref_day = _ref_date_only(reference_date)

    rows = db.execute(
        """
        SELECT id, name, company, whatsapp, email, cert_valid_until
        FROM clients
        WHERE active = 1 AND cert_valid_until != ''
        """
    ).fetchall()

    tpl = _get_renewal_template(db)
    sent = 0
    skipped = 0
    failed = 0
    attempted = 0
    logs: list[dict[str, Any]] = []

    for row in rows:
        client = dict(row)
        valid_until = client["cert_valid_until"]
        if not _DATE_RE.match(valid_until):
            continue
        try:
            exp_day = date.fromisoformat(valid_until)
        except ValueError:
            continue

        days_remaining = (exp_day - ref_day).days
        if days_remaining < 0:
            milestone = "expired"
        elif days_remaining in milestones:
            milestone = str(days_remaining)
        else:
            continue

        already = db.execute(
            """
            SELECT 1 FROM cert_alert_dispatches
            WHERE client_id = ? AND cert_valid_until = ? AND milestone = ?
            """,
            (client["id"], valid_until, milestone),
        ).fetchone()
        if already:
            skipped += 1
            continue

        yyyy, mm, dd = valid_until.split("-")
        vencimento_br = f"{dd}/{mm}/{yyyy}"
        text = render_template(
            tpl["body"],
            {
                "nome": client["name"],
                "empresa": client["company"] or client["name"],
                "competencia": comp_display,
                "vencimento": vencimento_br,
                "tipo": "Renovação de Certificado A1",
            },
        )["text"]

        await apply_evolution_batch_delay(active_provider, attempted)
        attempted += 1
        ok, entry = await dispatch_single_message(
            db,
            provider=active_provider,
            email_provider=email_provider,
            rule_id=None,
            client=client,
            template_id=tpl["id"],
            category="aviso",
            competence_key=comp_key,
            text=text,
            email_subject="Renovação de Certificado Digital A1",
            milestone=milestone,
        )
        if ok:
            db.execute(
                """
                INSERT OR IGNORE INTO cert_alert_dispatches (client_id, cert_valid_until, milestone, sent_at)
                VALUES (?, ?, ?, ?)
                """,
                (client["id"], valid_until, milestone, utc_now_iso()),
            )
            db.commit()
            sent += 1
        else:
            failed += 1
        logs.append(entry)

    return {"skippedDisabled": False, "sent": sent, "skipped": skipped, "failed": failed, "logs": logs}
