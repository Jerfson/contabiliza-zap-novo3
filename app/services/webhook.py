"""Evolution API webhook handler for automatic document receipt detection."""

from __future__ import annotations

import hmac
import logging
import sqlite3
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

import httpx

from app.core.errors import AppError
from app.services.clients import normalize_whatsapp
from app.services.receipts import mark_in_review_from_webhook
from app.services.settings import get_raw_settings

logger = logging.getLogger("contabilizazap.webhook")
_ATTACHMENT_KEYS = ("documentMessage", "imageMessage", "documentWithCaptionMessage")


def verify_webhook_secret(db: sqlite3.Connection, provided_secret: str | None) -> None:
    """Validate configured evolution_webhook_secret using constant-time comparison."""
    expected = get_raw_settings(db).get("evolution_webhook_secret", "")
    if not expected:
        return
    candidate = str(provided_secret or "").strip()
    if not candidate or not hmac.compare_digest(expected, candidate):
        raise AppError("Token de webhook inválido.", 401)


def _extract_attachment_label(message_obj: dict[str, Any]) -> str | None:
    """Return attachment description if message contains a document or image, else None."""
    if not isinstance(message_obj, dict):
        return None
    for key in _ATTACHMENT_KEYS:
        part = message_obj.get(key)
        if isinstance(part, dict):
            filename = str(part.get("fileName") or "").strip()
            if filename:
                return f"Anexo recebido via WhatsApp ({filename})"
            return "Imagem recebida via WhatsApp" if key == "imageMessage" else "Documento recebido via WhatsApp"
    return None


def _extract_sender_digits(remote_jid: str) -> str:
    """Extract normalized WhatsApp digits from Evolution remoteJid, ignoring groups and @lid."""
    jid = str(remote_jid or "").strip()
    if not jid or jid.endswith("@g.us") or jid.endswith("@lid"):
        return ""
    local_part = jid.split("@", 1)[0]
    try:
        return normalize_whatsapp(local_part)
    except AppError:
        return ""


def _whatsapp_candidates(whatsapp: str) -> list[str]:
    """Return exact number plus Brazilian 9th-digit variant (12 vs 13 digits)."""
    candidates = [whatsapp]
    if whatsapp.startswith("55"):
        if len(whatsapp) == 12:
            candidates.append(f"{whatsapp[:4]}9{whatsapp[4:]}")
        elif len(whatsapp) == 13 and whatsapp[4] == "9":
            candidates.append(f"{whatsapp[:4]}{whatsapp[5:]}")
    return candidates


def _find_active_client(db: sqlite3.Connection, whatsapp: str) -> sqlite3.Row | None:
    for candidate in _whatsapp_candidates(whatsapp):
        row = db.execute(
            "SELECT id FROM clients WHERE whatsapp = ? AND active = 1",
            (candidate,),
        ).fetchone()
        if row is not None:
            return row
    return None


def _pic_filename(url: str | None) -> str:
    """Extract the stable WhatsApp CDN filename from a profilePicUrl."""
    raw = str(url or "").strip()
    if not raw:
        return ""
    path = urlparse(raw).path
    return path.rsplit("/", 1)[-1] if "/" in path else path


def _resolve_lid_client(db: sqlite3.Connection, item: dict[str, Any], lid_jid: str) -> sqlite3.Row | None:
    """Resolve an @lid sender to an active client via Evolution contacts or unique pushName."""
    push_name = str(item.get("pushName") or "").strip()
    cfg = get_raw_settings(db)
    base_url = str(cfg.get("evolution_url") or "").strip().rstrip("/")
    instance = str(cfg.get("evolution_instance") or "").strip()
    api_key = str(cfg.get("evolution_api_key") or "").strip()

    if base_url and instance and api_key:
        try:
            res = httpx.post(
                f"{base_url}/chat/findContacts/{instance}",
                headers={"apikey": api_key},
                json={},
                timeout=3.0,
            )
            if res.status_code == 200:
                contacts = res.json()
                if isinstance(contacts, list):
                    lid_contact = next(
                        (c for c in contacts if isinstance(c, dict) and c.get("remoteJid") == lid_jid),
                        None,
                    )
                    lid_pic = _pic_filename((lid_contact or {}).get("profilePicUrl"))
                    lid_name = str((lid_contact or {}).get("pushName") or push_name).strip().lower()

                    phone_contacts = [
                        c
                        for c in contacts
                        if isinstance(c, dict) and str(c.get("remoteJid") or "").endswith("@s.whatsapp.net")
                    ]

                    if lid_pic:
                        for c in phone_contacts:
                            if _pic_filename(c.get("profilePicUrl")) == lid_pic:
                                digits = _extract_sender_digits(c.get("remoteJid") or "")
                                client = _find_active_client(db, digits) if digits else None
                                if client is not None:
                                    return client

                    if lid_name:
                        matched_clients: list[sqlite3.Row] = []
                        for c in phone_contacts:
                            if str(c.get("pushName") or "").strip().lower() == lid_name:
                                digits = _extract_sender_digits(c.get("remoteJid") or "")
                                client = _find_active_client(db, digits) if digits else None
                                if client is not None:
                                    matched_clients.append(client)
                        if len({int(c["id"]) for c in matched_clients}) == 1:
                            return matched_clients[0]
        except Exception as exc:
            logger.debug("Falha ao consultar contatos Evolution para %s: %s", lid_jid, exc)

    if push_name:
        rows = db.execute(
            "SELECT id FROM clients WHERE active = 1 AND lower(trim(name)) = lower(trim(?))",
            (push_name,),
        ).fetchall()
        if len(rows) == 1:
            return rows[0]

    return None


def process_evolution_webhook(
    db: sqlite3.Connection,
    payload: dict[str, Any],
    *,
    competence: str | None = None,
) -> dict[str, Any]:
    """Process Evolution API messages.upsert payload and mark matching active clients in_review."""
    event = str(payload.get("event") or "").strip().lower().replace("_", ".")
    if event != "messages.upsert":
        logger.info("Webhook ignorado: event=%s", event)
        return {"ok": True, "processed": 0, "ignored": 1, "updated_clients": []}

    raw_data = payload.get("data")
    items = raw_data if isinstance(raw_data, list) else ([raw_data] if isinstance(raw_data, dict) else [])
    if not items:
        return {"ok": True, "processed": 0, "ignored": 1, "updated_clients": []}

    comp = competence or datetime.now().strftime("%Y-%m")
    processed = 0
    ignored = 0
    updated_clients: list[int] = []

    for item in items:
        if not isinstance(item, dict):
            ignored += 1
            continue
        key = item.get("key") or {}
        if key.get("fromMe"):
            ignored += 1
            continue

        note = _extract_attachment_label(item.get("message") or {})
        if not note:
            ignored += 1
            continue

        remote_jid = str(key.get("remoteJid") or "").strip()
        whatsapp = _extract_sender_digits(remote_jid) or _extract_sender_digits(
            key.get("remoteJidAlt") or ""
        )
        client: sqlite3.Row | None = None
        if whatsapp:
            client = _find_active_client(db, whatsapp)
        elif remote_jid.endswith("@lid"):
            client = _resolve_lid_client(db, item, remote_jid)
        else:
            ignored += 1
            continue

        if client is None:
            logger.info("Webhook anexo ignorado: cliente nao encontrado para %s", whatsapp or remote_jid)
            ignored += 1
            continue

        res = mark_in_review_from_webhook(db, client["id"], competence=comp, notes=note)
        logger.info("Webhook processado: client_id=%s status=%s", client["id"], res.get("status"))
        processed += 1
        if res.get("updated"):
            updated_clients.append(int(client["id"]))

    return {
        "ok": True,
        "processed": processed,
        "ignored": ignored,
        "updated_clients": updated_clients,
    }
