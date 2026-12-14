"""Client management service."""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any

from app.core.errors import AppError


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def normalize_whatsapp(raw: Any, *, allow_empty: bool = False) -> str | None:
    """Normalize WhatsApp number to digits with default DDI 55 (or None if optional and empty)."""
    digits = re.sub(r"\D", "", str(raw or ""))
    if allow_empty and not digits:
        return None
    if digits.startswith("0") and len(digits) in (11, 12):
        digits = digits[1:]
    if len(digits) < 10 or len(digits) > 15:
        raise AppError("Informe um WhatsApp válido com DDD (10 a 15 dígitos).", 400)
    if len(digits) in (10, 11):
        return f"55{digits}"
    if digits.startswith("55") and len(digits) not in (12, 13):
        raise AppError("WhatsApp com DDI 55 deve ter 12 ou 13 dígitos (55 + DDD + número).", 400)
    if len(digits) == 12 and not digits.startswith("55"):
        raise AppError(
            "WhatsApp com 12 dígitos sem DDI 55 é inválido. Informe DDD + número (10 ou 11 dígitos) ou 55 + DDD + número.",
            400,
        )
    return digits


def parse_tags(raw_input: Any) -> list[str]:
    """Normalize tags from a list or comma-separated string."""
    items = raw_input if isinstance(raw_input, list) else str(raw_input or "").split(",")
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        cleaned = str(item).strip().lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            result.append(cleaned)
    return result


def _map_client_row(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    try:
        tags = json.loads(row["tags"] or "[]")
    except Exception:
        tags = []
    return {
        "id": row["id"],
        "name": row["name"],
        "company": row["company"],
        "whatsapp": row["whatsapp"] or "",
        "email": row["email"],
        "document": row["document"] or "",
        "cert_valid_until": row["cert_valid_until"] or "",
        "tags": tags,
        "active": bool(row["active"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def list_clients(
    db: sqlite3.Connection,
    *,
    search: str = "",
    status: str = "all",
    tag: str = "",
) -> list[dict[str, Any]]:
    """List clients filtered by search query, status, and tag."""
    rows = db.execute("SELECT * FROM clients ORDER BY name ASC").fetchall()
    q = str(search or "").strip().lower()
    tag_filter = str(tag or "").strip().lower()

    results: list[dict[str, Any]] = []
    for row in rows:
        client = _map_client_row(row)
        if not client:
            continue
        if status == "active" and not client["active"]:
            continue
        if status == "inactive" and client["active"]:
            continue
        if tag_filter and tag_filter not in client["tags"]:
            continue
        if q:
            hay = f"{client['name']} {client['company']} {client['whatsapp']} {client['email']} {client['document']}".lower()
            if q not in hay:
                continue
        results.append(client)
    return results


def get_client_by_id(db: sqlite3.Connection, client_id: int) -> dict[str, Any] | None:
    """Fetch a single client by ID."""
    row = db.execute("SELECT * FROM clients WHERE id = ?", (int(client_id),)).fetchone()
    return _map_client_row(row)


def create_client(db: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new client after validating required fields and uniqueness."""
    name = str((payload or {}).get("name") or "").strip()
    if not name:
        raise AppError("O nome do cliente é obrigatório.", 400)

    allow_empty_whatsapp = bool((payload or {}).get("allow_empty_whatsapp"))
    whatsapp = normalize_whatsapp((payload or {}).get("whatsapp"), allow_empty=allow_empty_whatsapp)
    company = str((payload or {}).get("company") or "").strip()
    email = str((payload or {}).get("email") or "").strip()
    document = str((payload or {}).get("document") or "").strip()
    cert_valid_until = str((payload or {}).get("cert_valid_until") or "").strip()
    tags = parse_tags((payload or {}).get("tags"))
    active_raw = (payload or {}).get("active")
    active = 1 if active_raw is None else (1 if active_raw else 0)

    if whatsapp is not None:
        existing = db.execute("SELECT id FROM clients WHERE whatsapp = ?", (whatsapp,)).fetchone()
        if existing:
            raise AppError("Já existe um cliente cadastrado com este WhatsApp.", 409)

    now = _utc_now_iso()
    cur = db.execute(
        """
        INSERT INTO clients (name, company, whatsapp, email, document, cert_valid_until, tags, active, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (name, company, whatsapp, email, document, cert_valid_until, json.dumps(tags), active, now, now),
    )
    db.commit()
    created = get_client_by_id(db, cur.lastrowid)
    assert created is not None
    return created


def update_client(db: sqlite3.Connection, client_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    """Update an existing client."""
    current = get_client_by_id(db, client_id)
    if not current:
        raise AppError("Cliente não encontrado.", 404)

    data = payload or {}
    name = str(data["name"]).strip() if data.get("name") is not None else current["name"]
    if not name:
        raise AppError("O nome do cliente é obrigatório.", 400)

    if data.get("whatsapp") is not None:
        allow_empty_whatsapp = bool(data.get("allow_empty_whatsapp")) or (
            current["whatsapp"] == "" and bool(current["cert_valid_until"])
        )
        whatsapp = normalize_whatsapp(data["whatsapp"], allow_empty=allow_empty_whatsapp)
    else:
        whatsapp = current["whatsapp"] or None

    if whatsapp is not None:
        duplicate = db.execute(
            "SELECT id FROM clients WHERE whatsapp = ? AND id != ?",
            (whatsapp, int(client_id)),
        ).fetchone()
        if duplicate:
            raise AppError("Já existe outro cliente cadastrado com este WhatsApp.", 409)

    company = str(data["company"]).strip() if data.get("company") is not None else current["company"]
    email = str(data["email"]).strip() if data.get("email") is not None else current["email"]
    document = str(data["document"]).strip() if data.get("document") is not None else current["document"]
    cert_valid_until = (
        str(data["cert_valid_until"]).strip()
        if data.get("cert_valid_until") is not None
        else current["cert_valid_until"]
    )
    tags = parse_tags(data["tags"]) if data.get("tags") is not None else current["tags"]
    active = (1 if data["active"] else 0) if data.get("active") is not None else (1 if current["active"] else 0)
    now = _utc_now_iso()

    db.execute(
        """
        UPDATE clients
        SET name = ?, company = ?, whatsapp = ?, email = ?, document = ?, cert_valid_until = ?, tags = ?, active = ?, updated_at = ?
        WHERE id = ?
        """,
        (name, company, whatsapp, email, document, cert_valid_until, json.dumps(tags), active, now, int(client_id)),
    )
    db.commit()
    updated = get_client_by_id(db, client_id)
    assert updated is not None
    return updated


def delete_or_deactivate_client(db: sqlite3.Connection, client_id: int) -> dict[str, Any]:
    """Deactivate client if it has dispatch logs, otherwise delete it."""
    current = get_client_by_id(db, client_id)
    if not current:
        raise AppError("Cliente não encontrado.", 404)

    logs_count = db.execute(
        "SELECT COUNT(*) AS count FROM dispatch_logs WHERE client_id = ?",
        (int(client_id),),
    ).fetchone()["count"]
    if logs_count > 0:
        updated = update_client(db, client_id, {"active": False})
        return {"action": "deactivated", "client": updated}

    db.execute("DELETE FROM clients WHERE id = ?", (int(client_id),))
    db.commit()
    return {"action": "deleted", "id": int(client_id)}
