"""Service for tracking client document receipts per competence (YYYY-MM)."""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any

from app.core.errors import AppError

_COMPETENCE_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
ALLOWED_RECEIPT_STATUSES = ("received", "in_review")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def validate_competence(competence: str | None, *, required: bool = False) -> str:
    """Validate YYYY-MM competence string or default to current month when optional."""
    raw = str(competence or "").strip()
    if not raw:
        if required:
            raise AppError("Competência é obrigatória no formato YYYY-MM.", 400)
        return datetime.now().strftime("%Y-%m")
    if not _COMPETENCE_RE.match(raw):
        raise AppError("Competência inválida. Use o formato YYYY-MM.", 400)
    return raw


def _parse_tags(raw_tags: str | None) -> list[str]:
    try:
        parsed = json.loads(raw_tags or "[]")
        return [str(t) for t in parsed] if isinstance(parsed, list) else []
    except Exception:
        return []


def get_received_client_ids(db: sqlite3.Connection, competence: str) -> set[int]:
    """Return IDs of clients already marked as received or in_review for a competence."""
    rows = db.execute(
        "SELECT client_id FROM client_receipts WHERE competence = ? AND status IN ('received', 'in_review')",
        (competence,),
    ).fetchall()
    return {int(row["client_id"]) for row in rows}


def list_receipts(
    db: sqlite3.Connection,
    *,
    competence: str = "",
    status: str = "all",
    tag: str = "",
    q: str = "",
) -> dict[str, Any]:
    """List active clients with receipt status for the target competence."""
    comp = validate_competence(competence, required=False)
    rows = db.execute(
        """
        SELECT c.id AS client_id, c.name, c.company, c.whatsapp, c.email, c.tags,
               r.status AS receipt_status, r.notes, r.received_at
        FROM clients c
        LEFT JOIN client_receipts r ON r.client_id = c.id AND r.competence = ?
        WHERE c.active = 1
        ORDER BY c.name COLLATE NOCASE ASC, c.id ASC
        """,
        (comp,),
    ).fetchall()

    total = len(rows)
    received_count = 0
    in_review_count = 0
    for row in rows:
        if row["received_at"]:
            if row["receipt_status"] == "in_review":
                in_review_count += 1
            else:
                received_count += 1
    pending_count = total - received_count - in_review_count

    norm_status = str(status or "all").strip().lower()
    if norm_status not in ("all", "received", "in_review", "pending"):
        raise AppError("Filtro de status inválido. Use all, received, in_review ou pending.", 400)
    norm_tag = str(tag or "").strip().lower()
    norm_q = str(q or "").strip().lower()

    items: list[dict[str, Any]] = []
    for row in rows:
        tags = _parse_tags(row["tags"])
        if row["received_at"] and row["receipt_status"] in ALLOWED_RECEIPT_STATUSES:
            item_status = row["receipt_status"]
        else:
            item_status = "pending"
        if norm_status != "all" and item_status != norm_status:
            continue
        if norm_tag and not any(t.lower() == norm_tag for t in tags):
            continue
        if norm_q:
            haystack = f"{row['name']} {row['company']} {row['whatsapp']}".lower()
            if norm_q not in haystack:
                continue
        items.append(
            {
                "client_id": row["client_id"],
                "name": row["name"],
                "company": row["company"],
                "whatsapp": row["whatsapp"],
                "tags": tags,
                "status": item_status,
                "notes": row["notes"] or "",
                "received_at": row["received_at"] or "",
            }
        )

    return {
        "competence": comp,
        "summary": {
            "total": total,
            "received": received_count,
            "in_review": in_review_count,
            "pending": pending_count,
        },
        "items": items,
    }


def _get_client_or_404(db: sqlite3.Connection, client_id: int) -> sqlite3.Row:
    row = db.execute("SELECT * FROM clients WHERE id = ?", (int(client_id),)).fetchone()
    if row is None:
        raise AppError("Cliente não encontrado.", 404)
    return row


def mark_received(
    db: sqlite3.Connection,
    client_id: int,
    *,
    competence: str,
    notes: str = "",
    status: str = "received",
) -> dict[str, Any]:
    """Mark a client receipt status ('received' or 'in_review') for a competence."""
    if status not in ALLOWED_RECEIPT_STATUSES:
        raise AppError("Status de recebimento inválido.", 400)
    comp = validate_competence(competence, required=True)
    _get_client_or_404(db, client_id)
    now = _utc_now_iso()
    clean_notes = str(notes or "").strip()

    db.execute(
        """
        INSERT INTO client_receipts (client_id, competence, status, notes, received_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(client_id, competence) DO UPDATE SET
          status = excluded.status,
          notes = excluded.notes,
          received_at = excluded.received_at
        """,
        (int(client_id), comp, status, clean_notes, now),
    )
    db.commit()

    return {
        "client_id": int(client_id),
        "competence": comp,
        "status": status,
        "notes": clean_notes,
        "received_at": now,
    }


def mark_in_review_from_webhook(
    db: sqlite3.Connection,
    client_id: int,
    *,
    competence: str,
    notes: str = "",
) -> dict[str, Any]:
    """Move client to 'in_review' unless already confirmed as 'received'."""
    comp = validate_competence(competence, required=True)
    existing = db.execute(
        "SELECT status FROM client_receipts WHERE client_id = ? AND competence = ?",
        (int(client_id), comp),
    ).fetchone()
    if existing is not None and existing["status"] == "received":
        return {"updated": False, "client_id": int(client_id), "competence": comp, "status": "received"}

    res = mark_received(db, client_id, competence=comp, notes=notes, status="in_review")
    return {"updated": True, **res}


def unmark_received(
    db: sqlite3.Connection,
    client_id: int,
    *,
    competence: str,
) -> dict[str, Any]:
    """Revert a client's receipt status back to pending for a competence."""
    comp = validate_competence(competence, required=True)
    _get_client_or_404(db, client_id)

    db.execute(
        "DELETE FROM client_receipts WHERE client_id = ? AND competence = ?",
        (int(client_id), comp),
    )
    db.commit()

    return {
        "ok": True,
        "client_id": int(client_id),
        "competence": comp,
        "status": "pending",
    }


async def reject_receipt(
    db: sqlite3.Connection,
    client_id: int,
    *,
    competence: str,
    notify: bool = False,
    provider: Any = None,
) -> dict[str, Any]:
    """Reject a receipt under review back to pending and optionally notify client."""
    from app.services.dispatcher import dispatch_single_message
    from app.services.provider import resolve_active_provider

    comp = validate_competence(competence, required=True)
    client_row = _get_client_or_404(db, client_id)

    db.execute(
        "DELETE FROM client_receipts WHERE client_id = ? AND competence = ?",
        (int(client_id), comp),
    )
    db.commit()

    notified = False
    if notify:
        if not int(client_row["active"] or 0) or not str(client_row["whatsapp"] or "").strip():
            raise AppError("Cliente inativo ou sem WhatsApp cadastrado para envio de aviso.", 400)
        year, month = comp.split("-")
        comp_display = f"{month}/{year}"
        text = (
            f"Olá {client_row['name']}! Recebemos seu arquivo referente à competência {comp_display}, "
            "mas ele não corresponde ao documento esperado. Poderia enviar novamente, por favor?"
        )
        active_wa = provider if provider is not None else resolve_active_provider(db)
        ok, _entry = await dispatch_single_message(
            db,
            provider=active_wa,
            email_provider=None,
            rule_id=None,
            client=dict(client_row),
            template_id=None,
            category="aviso",
            competence_key=comp,
            text=text,
            email_subject="",
        )
        notified = ok

    return {
        "ok": True,
        "client_id": int(client_id),
        "competence": comp,
        "status": "pending",
        "notified": notified,
    }
