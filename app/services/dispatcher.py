"""Message dispatch execution, logs, and dashboard statistics."""

from __future__ import annotations

import asyncio
import math
import random
import sqlite3
import uuid
from datetime import date, datetime, timezone
from typing import Any

from app.core.errors import AppError
from app.services.clients import list_clients
from app.services.provider import LocalWhatsappProvider, build_whatsapp_link
from app.services.settings import get_raw_settings
from app.services.templates import TEMPLATE_CATEGORIES, get_template_by_id, render_template

CATEGORY_LABELS = {
    "maquininha": "Extrato de Maquininha",
    "imposto": "Imposto",
    "aviso": "Aviso Avulso",
}

EVOLUTION_BATCH_DELAY_MIN_SECONDS = 8.0
EVOLUTION_BATCH_DELAY_MAX_SECONDS = 15.0


async def apply_evolution_batch_delay(
    provider: Any,
    attempted_count: int,
    *,
    block_size: int = 0,
    block_pause_min: float = 0.0,
    block_pause_max: float = 0.0,
    cancel_event: asyncio.Event | None = None,
) -> float:
    """Wait a randomized 8-15s interval (or extended block pause) between Evolution API messages."""
    if attempted_count <= 0:
        return 0.0
    if getattr(provider, "channel", "") != "evolution_api":
        return 0.0
    if getattr(provider, "_client_factory", None) is not None:
        return 0.0

    if block_size > 0 and attempted_count % block_size == 0 and block_pause_max > 0:
        low = max(0.0, float(block_pause_min))
        high = max(low, float(block_pause_max))
        delay = random.uniform(low, high)
    else:
        delay = random.uniform(EVOLUTION_BATCH_DELAY_MIN_SECONDS, EVOLUTION_BATCH_DELAY_MAX_SECONDS)

    if cancel_event is not None:
        try:
            await asyncio.wait_for(cancel_event.wait(), timeout=delay)
        except asyncio.TimeoutError:
            pass
    else:
        await asyncio.sleep(delay)
    return delay


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def get_competence_strings(date_input: datetime | date | str | None = None) -> dict[str, Any]:
    """Compute day_of_month, YYYY-MM competence key, and MM/YYYY display string."""
    if date_input is None:
        dt = datetime.now()
    elif isinstance(date_input, datetime):
        dt = date_input
    elif isinstance(date_input, date):
        dt = datetime(date_input.year, date_input.month, date_input.day)
    else:
        dt = datetime.fromisoformat(str(date_input).replace("Z", "+00:00"))

    month_str = f"{dt.month:02d}"
    return {
        "day_of_month": dt.day,
        "competence_key": f"{dt.year}-{month_str}",
        "competence_display": f"{month_str}/{dt.year}",
    }


async def send_simultaneous_email(
    db: sqlite3.Connection,
    *,
    email_provider: Any,
    rule_id: int | None,
    client: dict[str, Any],
    template_id: int | None,
    category: str,
    competence_key: str,
    text: str,
    subject: str,
) -> None:
    """Send simultaneous email if email_provider is configured and record log."""
    if email_provider is None:
        return
    email_res = await email_provider.send(client=client, message=text, subject=subject)
    now = utc_now_iso()
    db.execute(
        """
        INSERT INTO dispatch_logs (rule_id, client_id, template_id, category, competence, rendered_message, channel, status, error_message, sent_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            rule_id,
            client["id"],
            template_id,
            category,
            competence_key,
            text,
            email_res.get("channel") or "email_smtp",
            "enviado" if email_res.get("ok") else "falhou",
            "" if email_res.get("ok") else (email_res.get("error") or "Erro ao enviar e-mail."),
            now,
        ),
    )
    db.commit()


async def dispatch_single_message(
    db: sqlite3.Connection,
    *,
    provider: Any,
    email_provider: Any,
    rule_id: int | None,
    client: dict[str, Any],
    template_id: int | None,
    category: str,
    competence_key: str,
    text: str,
    email_subject: str,
    include_rendered: bool = False,
    milestone: str | None = None,
) -> tuple[bool, dict[str, Any]]:
    """Send a single WhatsApp message, log result, and trigger simultaneous email."""
    res = await provider.send(client=client, message=text, category=category)
    now = utc_now_iso()
    ok = bool(res.get("ok"))
    status = "enviado" if ok else "falhou"
    err_msg = "" if ok else (res.get("error") or "Erro desconhecido")

    cur = db.execute(
        """
        INSERT INTO dispatch_logs (rule_id, client_id, template_id, category, competence, rendered_message, channel, status, error_message, sent_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (rule_id, client["id"], template_id, category, competence_key, text, res["channel"], status, err_msg, now),
    )
    db.commit()

    entry: dict[str, Any] = {
        "id": cur.lastrowid,
        "client_id": client["id"],
        "client_name": client["name"],
        "category": category,
        "competence": competence_key,
        "status": status,
    }
    if include_rendered:
        entry["rendered_message"] = text
    if milestone is not None:
        entry["milestone"] = milestone
    if ok:
        entry["whatsapp_link"] = res.get("link")
    else:
        entry["error_message"] = res.get("error")

    await send_simultaneous_email(
        db,
        email_provider=email_provider,
        rule_id=rule_id,
        client=client,
        template_id=template_id,
        category=category,
        competence_key=competence_key,
        text=text,
        subject=email_subject,
    )
    return ok, entry


async def process_rules_for_date(
    db: sqlite3.Connection,
    provider: Any = None,
    options: dict[str, Any] | None = None,
    email_provider: Any = None,
) -> dict[str, Any]:
    """Process all active rules for the target day with competence-level idempotency."""
    active_provider = provider or LocalWhatsappProvider()
    opts = options or {}
    comp = get_competence_strings(opts.get("date"))
    target_day = int(opts["dayOfMonth"]) if opts.get("dayOfMonth") is not None else comp["day_of_month"]
    comp_key = opts.get("competence") or comp["competence_key"]
    comp_display = comp["competence_display"]

    respect_time = bool(opts.get("respectTime"))
    if respect_time:
        current_time = str(opts.get("currentTime") or "").strip() or datetime.now().strftime("%H:%M")
        rules = db.execute(
            """
            SELECT r.*, t.body AS template_body
            FROM reminder_rules r
            JOIN templates t ON t.id = r.template_id
            WHERE r.active = 1
              AND r.day_of_month = ?
              AND COALESCE(NULLIF(r.send_time, ''), '00:00') <= ?
            """,
            (target_day, current_time),
        ).fetchall()
    else:
        rules = db.execute(
            """
            SELECT r.*, t.body AS template_body
            FROM reminder_rules r
            JOIN templates t ON t.id = r.template_id
            WHERE r.active = 1 AND r.day_of_month = ?
            """,
            (target_day,),
        ).fetchall()

    sent = 0
    skipped = 0
    failed = 0
    attempted = 0
    created_logs: list[dict[str, Any]] = []

    from app.services.receipts import get_received_client_ids

    received_client_ids = get_received_client_ids(db, comp_key)

    for rule in rules:
        clients = list_clients(db, status="active", tag=rule["target_tag"] or "")
        for client in clients:
            if client["id"] in received_client_ids:
                skipped += 1
                continue

            already_sent = db.execute(
                """
                SELECT id FROM dispatch_logs
                WHERE rule_id = ? AND client_id = ? AND competence = ? AND status = 'enviado'
                LIMIT 1
                """,
                (rule["id"], client["id"], comp_key),
            ).fetchone()
            if already_sent:
                skipped += 1
                continue

            vencimento = f"Dia {rule['day_of_month']:02d}/{comp_display}"
            text = render_template(
                rule["template_body"],
                {
                    "nome": client["name"],
                    "empresa": client["company"] or client["name"],
                    "competencia": comp_display,
                    "vencimento": vencimento,
                    "tipo": CATEGORY_LABELS.get(rule["category"], rule["category"]),
                },
            )["text"]

            await apply_evolution_batch_delay(active_provider, attempted)
            attempted += 1
            ok, entry = await dispatch_single_message(
                db,
                provider=active_provider,
                email_provider=email_provider,
                rule_id=rule["id"],
                client=client,
                template_id=rule["template_id"],
                category=rule["category"],
                competence_key=comp_key,
                text=text,
                email_subject=f"{rule['name']} — {comp_display}",
            )
            if ok:
                sent += 1
            else:
                failed += 1
            created_logs.append(entry)

    return {
        "dayOfMonth": target_day,
        "competence": comp_key,
        "rulesMatched": len(rules),
        "sent": sent,
        "skipped": skipped,
        "failed": failed,
        "logs": created_logs,
    }


def _prepare_adhoc_context(db: sqlite3.Connection, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Validate and resolve ad-hoc dispatch targets, template, competence, and batch settings."""
    data = payload or {}
    comp = get_competence_strings()
    comp_key = comp["competence_key"]
    comp_display_default = comp["competence_display"]

    template = get_template_by_id(db, data["template_id"]) if data.get("template_id") else None
    raw_body = (
        str(data["custom_body"]).strip()
        if data.get("custom_body") is not None
        else (template["body"] if template else "")
    )
    if not raw_body:
        raise AppError("Informe um template ou corpo de mensagem para o aviso.", 400)

    category = (
        data["category"]
        if data.get("category") in TEMPLATE_CATEGORIES
        else (template["category"] if template else "aviso")
    )

    targets = list_clients(db, status="active", tag=data.get("tag") or "")
    client_ids = data.get("client_ids")
    if isinstance(client_ids, list) and len(client_ids) > 0:
        allowed_ids = {int(cid) for cid in client_ids}
        targets = [c for c in targets if c["id"] in allowed_ids]

    if not targets:
        raise AppError("Nenhum cliente ativo selecionado para o envio.", 400)

    cfg = get_raw_settings(db)
    return {
        "raw_body": raw_body,
        "category": category,
        "targets": targets,
        "template_id": template["id"] if template else None,
        "comp_key": comp_key,
        "comp_display": str(data.get("competence") or comp_display_default).strip(),
        "vencimento": str(data.get("vencimento") or "").strip(),
        "block_size": int(cfg.get("adhoc_batch_size", 20)),
        "block_pause_min": float(cfg.get("adhoc_block_pause_min_seconds", 120)),
        "block_pause_max": float(cfg.get("adhoc_block_pause_max_seconds", 180)),
    }


def _render_adhoc_text(ctx: dict[str, Any], client: dict[str, Any]) -> str:
    return render_template(
        ctx["raw_body"],
        {
            "nome": client["name"],
            "empresa": client["company"] or client["name"],
            "competencia": ctx["comp_display"],
            "vencimento": ctx["vencimento"],
            "tipo": CATEGORY_LABELS.get(ctx["category"], ctx["category"]),
        },
    )["text"]


async def send_adhoc(
    db: sqlite3.Connection,
    provider: Any = None,
    payload: dict[str, Any] | None = None,
    email_provider: Any = None,
) -> dict[str, Any]:
    """Send ad-hoc personalized messages to selected clients or by tag."""
    active_provider = provider or LocalWhatsappProvider()
    ctx = _prepare_adhoc_context(db, payload)
    sent = 0
    failed = 0
    logs: list[dict[str, Any]] = []

    for idx, client in enumerate(ctx["targets"]):
        await apply_evolution_batch_delay(
            active_provider,
            idx,
            block_size=ctx["block_size"],
            block_pause_min=ctx["block_pause_min"],
            block_pause_max=ctx["block_pause_max"],
        )
        text = _render_adhoc_text(ctx, client)
        ok, entry = await dispatch_single_message(
            db,
            provider=active_provider,
            email_provider=email_provider,
            rule_id=None,
            client=client,
            template_id=ctx["template_id"],
            category=ctx["category"],
            competence_key=ctx["comp_key"],
            text=text,
            email_subject=f"{CATEGORY_LABELS.get(ctx['category'], 'Comunicado')} — {ctx['comp_display']}",
            include_rendered=True,
        )
        if ok:
            sent += 1
        else:
            failed += 1
        logs.append(entry)

    return {"sent": sent, "failed": failed, "total": len(ctx["targets"]), "logs": logs}


class AdHocJobManager:
    """In-memory background job manager for ad-hoc batch dispatches."""

    def __init__(self) -> None:
        self._task: asyncio.Task[Any] | None = None
        self._cancel_event: asyncio.Event | None = None
        self._state: dict[str, Any] = {
            "job_id": "",
            "status": "idle",
            "phase": "idle",
            "total": 0,
            "processed": 0,
            "sent": 0,
            "failed": 0,
            "block_size": 20,
            "current_block": 0,
            "total_blocks": 0,
            "cancel_requested": False,
            "error": "",
            "logs": [],
            "started_at": "",
            "finished_at": None,
        }

    def get_status(self) -> dict[str, Any]:
        snapshot = dict(self._state)
        snapshot["logs"] = list(self._state["logs"])
        return snapshot

    def start(
        self,
        db: sqlite3.Connection,
        provider: Any,
        payload: dict[str, Any] | None = None,
        email_provider: Any = None,
    ) -> dict[str, Any]:
        if self._task is not None and not self._task.done():
            raise AppError("Já existe um envio avulso em andamento. Aguarde ou cancele antes de iniciar outro.", 409)

        active_provider = provider or LocalWhatsappProvider()
        ctx = _prepare_adhoc_context(db, payload)
        total = len(ctx["targets"])
        block_size = max(1, ctx["block_size"])
        total_blocks = math.ceil(total / block_size)

        self._cancel_event = asyncio.Event()
        self._state = {
            "job_id": str(uuid.uuid4()),
            "status": "running",
            "phase": "sending",
            "total": total,
            "processed": 0,
            "sent": 0,
            "failed": 0,
            "block_size": block_size,
            "current_block": 1,
            "total_blocks": total_blocks,
            "cancel_requested": False,
            "error": "",
            "logs": [],
            "started_at": utc_now_iso(),
            "finished_at": None,
        }
        self._task = asyncio.create_task(self._run(db, active_provider, email_provider, ctx))
        return self.get_status()

    async def _run(
        self,
        db: sqlite3.Connection,
        provider: Any,
        email_provider: Any,
        ctx: dict[str, Any],
    ) -> None:
        cancel_event = self._cancel_event
        assert cancel_event is not None
        block_size = max(1, ctx["block_size"])

        try:
            for idx, client in enumerate(ctx["targets"]):
                if cancel_event.is_set():
                    break

                if idx > 0:
                    is_block_boundary = idx % block_size == 0 and ctx["block_pause_max"] > 0
                    self._state["phase"] = "pausing_between_blocks" if is_block_boundary else "waiting_next_message"
                    await apply_evolution_batch_delay(
                        provider,
                        idx,
                        block_size=ctx["block_size"],
                        block_pause_min=ctx["block_pause_min"],
                        block_pause_max=ctx["block_pause_max"],
                        cancel_event=cancel_event,
                    )
                    if cancel_event.is_set():
                        break

                self._state["current_block"] = (idx // block_size) + 1
                self._state["phase"] = "sending"
                text = _render_adhoc_text(ctx, client)
                ok, entry = await dispatch_single_message(
                    db,
                    provider=provider,
                    email_provider=email_provider,
                    rule_id=None,
                    client=client,
                    template_id=ctx["template_id"],
                    category=ctx["category"],
                    competence_key=ctx["comp_key"],
                    text=text,
                    email_subject=f"{CATEGORY_LABELS.get(ctx['category'], 'Comunicado')} — {ctx['comp_display']}",
                    include_rendered=True,
                )
                self._state["processed"] += 1
                if ok:
                    self._state["sent"] += 1
                else:
                    self._state["failed"] += 1
                self._state["logs"].append(entry)

            self._state["status"] = "cancelled" if cancel_event.is_set() else "completed"
            self._state["phase"] = "done"
            self._state["finished_at"] = utc_now_iso()
        except Exception as exc:
            self._state["status"] = "failed"
            self._state["phase"] = "done"
            self._state["error"] = str(exc)
            self._state["finished_at"] = utc_now_iso()

    def cancel(self) -> dict[str, Any]:
        if self._task is None or self._task.done() or self._cancel_event is None:
            raise AppError("Nenhum envio avulso em andamento para cancelar.", 400)
        self._state["cancel_requested"] = True
        self._cancel_event.set()
        return self.get_status()


def _build_log_where(
    *,
    client_id: str | int = "",
    category: str = "",
    status: str = "",
    competence: str = "",
    date_from: str = "",
    date_to: str = "",
    extra_conditions: list[str] | None = None,
    extra_params: list[Any] | None = None,
) -> tuple[str, list[Any]]:
    """Build parameterized WHERE clause for dispatch_logs queries."""
    conditions: list[str] = list(extra_conditions or [])
    params: list[Any] = list(extra_params or [])

    if client_id not in ("", None):
        conditions.append("l.client_id = ?")
        params.append(int(client_id))
    if category:
        conditions.append("l.category = ?")
        params.append(str(category))
    if status:
        conditions.append("l.status = ?")
        params.append(str(status))
    if competence:
        conditions.append("l.competence = ?")
        params.append(str(competence).strip())
    if date_from:
        conditions.append("l.sent_at >= ?")
        params.append(f"{str(date_from).strip()}T00:00:00.000Z")
    if date_to:
        conditions.append("l.sent_at <= ?")
        params.append(f"{str(date_to).strip()}T23:59:59.999Z")

    where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return where_sql, params


def list_logs(
    db: sqlite3.Connection,
    *,
    client_id: str | int = "",
    category: str = "",
    status: str = "",
    competence: str = "",
    date_from: str = "",
    date_to: str = "",
    limit: int | str = 100,
) -> list[dict[str, Any]]:
    """List dispatch logs with optional filters."""
    where_sql, params = _build_log_where(
        client_id=client_id,
        category=category,
        status=status,
        competence=competence,
        date_from=date_from,
        date_to=date_to,
    )
    try:
        parsed_limit = int(limit or 100)
    except (TypeError, ValueError):
        parsed_limit = 100
    safe_limit = max(1, min(500, parsed_limit))

    rows = db.execute(
        f"""
        SELECT l.*, c.name AS client_name, c.company AS client_company, c.whatsapp AS client_whatsapp
        FROM dispatch_logs l
        JOIN clients c ON c.id = l.client_id
        {where_sql}
        ORDER BY l.id DESC
        LIMIT ?
        """,
        (*params, safe_limit),
    ).fetchall()

    return [
        {**dict(r), "whatsapp_link": build_whatsapp_link(r["client_whatsapp"], r["rendered_message"])}
        for r in rows
    ]


async def _execute_log_retry(
    db: sqlite3.Connection,
    row: sqlite3.Row,
    *,
    provider: Any = None,
    email_provider: Any = None,
    wa_attempted: int = 0,
) -> dict[str, Any]:
    """Re-attempt delivery for a single failed dispatch_logs row and update it in-place."""
    from app.services.provider import resolve_active_provider
    from app.services.smtp import resolve_active_email_provider

    if row["status"] != "falhou":
        raise AppError("Apenas disparos com status 'falhou' podem ser reenviados.", 400)
    if not int(row["client_active"] or 0):
        raise AppError("Cliente inativo não pode receber reenvio.", 400)

    client_dict = {
        "id": row["client_id"],
        "name": row["client_name"],
        "company": row["client_company"],
        "whatsapp": row["client_whatsapp"],
        "email": row["client_email"],
    }

    if row["channel"] == "email_smtp":
        if not str(row["client_email"] or "").strip():
            raise AppError("Cliente não possui e-mail cadastrado.", 400)
        active_email = email_provider if email_provider is not None else resolve_active_email_provider(db)
        if active_email is None:
            raise AppError("Provedor SMTP não está habilitado ou configurado.", 400)
        subject = CATEGORY_LABELS.get(row["category"], "Lembrete Contábil")
        res = await active_email.send(client=client_dict, message=row["rendered_message"], subject=subject)
    else:
        if not str(row["client_whatsapp"] or "").strip():
            raise AppError("Cliente não possui WhatsApp cadastrado.", 400)
        active_wa = provider if provider is not None else resolve_active_provider(db)
        await apply_evolution_batch_delay(active_wa, wa_attempted)
        res = await active_wa.send(
            client=client_dict,
            message=row["rendered_message"],
            category=row["category"],
        )

    ok = bool(res.get("ok"))
    new_status = "enviado" if ok else "falhou"
    err_msg = "" if ok else (res.get("error") or "Erro desconhecido")
    new_channel = res.get("channel") or row["channel"]
    now = utc_now_iso()
    new_retry_count = int(row["retry_count"] or 0) + 1

    db.execute(
        """
        UPDATE dispatch_logs
        SET status = ?, error_message = ?, channel = ?, sent_at = ?, retry_count = ?
        WHERE id = ?
        """,
        (new_status, err_msg, new_channel, now, new_retry_count, row["id"]),
    )
    db.commit()

    return {
        "ok": ok,
        "id": row["id"],
        "status": new_status,
        "channel": new_channel,
        "retry_count": new_retry_count,
        "error_message": err_msg,
        "sent_at": now,
        "wa_link": res.get("link") or "",
    }


async def retry_dispatch_log(
    db: sqlite3.Connection,
    log_id: int,
    *,
    provider: Any = None,
    email_provider: Any = None,
) -> dict[str, Any]:
    """Retry a single failed dispatch log by ID."""
    row = db.execute(
        """
        SELECT l.*, c.name AS client_name, c.company AS client_company,
               c.whatsapp AS client_whatsapp, c.email AS client_email, c.active AS client_active
        FROM dispatch_logs l
        JOIN clients c ON c.id = l.client_id
        WHERE l.id = ?
        """,
        (int(log_id),),
    ).fetchone()
    if row is None:
        raise AppError("Registro de disparo não encontrado.", 404)
    return await _execute_log_retry(db, row, provider=provider, email_provider=email_provider)


async def retry_failed_logs(
    db: sqlite3.Connection,
    *,
    client_id: str | int = "",
    category: str = "",
    competence: str = "",
    date_from: str = "",
    date_to: str = "",
    limit: int = 200,
    provider: Any = None,
    email_provider: Any = None,
) -> dict[str, Any]:
    """Retry all failed dispatch logs matching the active history filters."""
    where_sql, params = _build_log_where(
        client_id=client_id,
        category=category,
        status="falhou",
        competence=competence,
        date_from=date_from,
        date_to=date_to,
    )
    safe_limit = max(1, min(500, int(limit or 200)))
    rows = db.execute(
        f"""
        SELECT l.*, c.name AS client_name, c.company AS client_company,
               c.whatsapp AS client_whatsapp, c.email AS client_email, c.active AS client_active
        FROM dispatch_logs l
        JOIN clients c ON c.id = l.client_id
        {where_sql}
        ORDER BY l.id ASC
        LIMIT ?
        """,
        (*params, safe_limit),
    ).fetchall()

    sent = 0
    failed = 0
    wa_attempted = 0
    items: list[dict[str, Any]] = []
    for row in rows:
        try:
            result = await _execute_log_retry(
                db,
                row,
                provider=provider,
                email_provider=email_provider,
                wa_attempted=wa_attempted,
            )
            if row["channel"] != "email_smtp":
                wa_attempted += 1
            if result["ok"]:
                sent += 1
            else:
                failed += 1
            items.append({
                "id": result["id"],
                "status": result["status"],
                "retry_count": result["retry_count"],
                "error_message": result["error_message"],
            })
        except AppError as exc:
            failed += 1
            items.append({
                "id": row["id"],
                "status": "falhou",
                "retry_count": int(row["retry_count"] or 0),
                "error_message": exc.message,
            })

    return {"processed": len(rows), "sent": sent, "failed": failed, "items": items}


async def process_failed_retries(
    db: sqlite3.Connection,
    provider: Any = None,
    email_provider: Any = None,
    *,
    max_retries: int = 3,
) -> dict[str, int]:
    """Automatically retry failed dispatches with retry_count below max_retries."""
    rows = db.execute(
        """
        SELECT l.*, c.name AS client_name, c.company AS client_company,
               c.whatsapp AS client_whatsapp, c.email AS client_email, c.active AS client_active
        FROM dispatch_logs l
        JOIN clients c ON c.id = l.client_id
        WHERE l.status = 'falhou'
          AND COALESCE(l.retry_count, 0) < ?
          AND c.active = 1
        ORDER BY l.id ASC
        LIMIT 100
        """,
        (int(max_retries),),
    ).fetchall()

    sent = 0
    failed = 0
    wa_attempted = 0
    for row in rows:
        try:
            result = await _execute_log_retry(
                db,
                row,
                provider=provider,
                email_provider=email_provider,
                wa_attempted=wa_attempted,
            )
            if row["channel"] != "email_smtp":
                wa_attempted += 1
            if result["ok"]:
                sent += 1
            else:
                failed += 1
        except Exception:
            failed += 1

    return {"processed": len(rows), "sent": sent, "failed": failed}


def get_dashboard_stats(
    db: sqlite3.Connection,
    *,
    days: int = 30,
    reference_date: datetime | date | str | None = None,
) -> dict[str, Any]:
    """Compute dashboard summary metrics, expiring certificates, and recent logs."""
    from app.services.cert_alerts import get_expiring_certificates, normalize_alert_days

    comp_key = get_competence_strings(reference_date)["competence_key"]
    active_clients = db.execute("SELECT COUNT(*) AS count FROM clients WHERE active = 1").fetchone()["count"]
    total_clients = db.execute("SELECT COUNT(*) AS count FROM clients").fetchone()["count"]
    active_rules = db.execute("SELECT COUNT(*) AS count FROM reminder_rules WHERE active = 1").fetchone()["count"]
    sent_this_month = db.execute(
        "SELECT COUNT(*) AS count FROM dispatch_logs WHERE competence = ? AND status = 'enviado'",
        (comp_key,),
    ).fetchone()["count"]
    failed_this_month = db.execute(
        "SELECT COUNT(*) AS count FROM dispatch_logs WHERE competence = ? AND status = 'falhou'",
        (comp_key,),
    ).fetchone()["count"]

    cert_alert_days = normalize_alert_days(days)
    cert_alerts = get_expiring_certificates(db, days=cert_alert_days, reference_date=reference_date)
    recent_logs = list_logs(db, limit=8)

    return {
        "competence": comp_key,
        "activeClients": active_clients,
        "totalClients": total_clients,
        "activeRules": active_rules,
        "sentThisMonth": sent_this_month,
        "failedThisMonth": failed_this_month,
        "certAlertDays": cert_alert_days,
        "certAlertsCount": len(cert_alerts),
        "certAlerts": cert_alerts,
        "recentLogs": recent_logs,
    }
