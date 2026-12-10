"""Reminder rules CRUD and toggle service."""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from typing import Any

from app.core.errors import AppError
from app.services.templates import TEMPLATE_CATEGORIES, get_template_by_id

_TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def normalize_send_time(raw: Any) -> str:
    """Validate HH:MM (24h) send_time, defaulting empty/None to '00:00'."""
    text = str(raw or "").strip()
    if not text:
        return "00:00"
    if not _TIME_RE.match(text):
        raise AppError("Horário inválido. Use o formato HH:MM (00:00 a 23:59).", 400)
    return text


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def list_rules(db: sqlite3.Connection) -> list[dict[str, Any]]:
    """List all reminder rules joined with template title."""
    rows = db.execute(
        """
        SELECT r.*, t.title AS template_title
        FROM reminder_rules r
        JOIN templates t ON t.id = r.template_id
        ORDER BY r.day_of_month ASC, r.send_time ASC, r.id ASC
        """
    ).fetchall()
    return [{**dict(r), "active": bool(r["active"])} for r in rows]


def _validate_rule_payload(
    db: sqlite3.Connection, payload: dict[str, Any] | None
) -> tuple[str, int, str, int, str, str]:
    """Validate and normalize rule fields for create and update."""
    data = payload or {}
    name = str(data.get("name") or "").strip()
    if not name:
        raise AppError("O nome da regra é obrigatório.", 400)

    try:
        day_of_month = int(data.get("day_of_month"))  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise AppError("O dia do mês deve estar entre 1 e 28.", 400) from exc

    if day_of_month < 1 or day_of_month > 28:
        raise AppError("O dia do mês deve estar entre 1 e 28.", 400)

    send_time = normalize_send_time(data.get("send_time"))

    try:
        template_id = int(data.get("template_id"))  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise AppError("Template selecionado não encontrado.", 404) from exc

    template = get_template_by_id(db, template_id)
    if not template:
        raise AppError("Template selecionado não encontrado.", 404)

    target_tag = str(data.get("target_tag") or "").strip().lower()
    raw_cat = data.get("category")
    category = raw_cat if raw_cat in TEMPLATE_CATEGORIES else template["category"]
    return name, template_id, category, day_of_month, send_time, target_tag


def _get_rule_with_template(db: sqlite3.Connection, rule_id: int) -> dict[str, Any]:
    """Fetch a single rule joined with its template title."""
    row = db.execute(
        """
        SELECT r.*, t.title AS template_title
        FROM reminder_rules r
        JOIN templates t ON t.id = r.template_id
        WHERE r.id = ?
        """,
        (int(rule_id),),
    ).fetchone()
    assert row is not None
    return {**dict(row), "active": bool(row["active"])}


def create_rule(db: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new automatic reminder rule."""
    name, template_id, category, day_of_month, send_time, target_tag = _validate_rule_payload(db, payload)
    now = _utc_now_iso()
    cur = db.execute(
        """
        INSERT INTO reminder_rules (name, template_id, category, day_of_month, send_time, target_tag, active, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (name, template_id, category, day_of_month, send_time, target_tag, 1, now),
    )
    db.commit()
    assert cur.lastrowid is not None
    return _get_rule_with_template(db, cur.lastrowid)


def update_rule(db: sqlite3.Connection, rule_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    """Update an existing automatic reminder rule."""
    existing = db.execute("SELECT id FROM reminder_rules WHERE id = ?", (int(rule_id),)).fetchone()
    if not existing:
        raise AppError("Regra não encontrada.", 404)

    name, template_id, category, day_of_month, send_time, target_tag = _validate_rule_payload(db, payload)
    db.execute(
        """
        UPDATE reminder_rules
        SET name = ?, template_id = ?, category = ?, day_of_month = ?, send_time = ?, target_tag = ?
        WHERE id = ?
        """,
        (name, template_id, category, day_of_month, send_time, target_tag, int(rule_id)),
    )
    db.commit()
    return _get_rule_with_template(db, int(rule_id))


def toggle_rule(db: sqlite3.Connection, rule_id: int, active: bool | None = None) -> dict[str, Any]:
    """Toggle or set a reminder rule's active flag."""
    existing = db.execute("SELECT * FROM reminder_rules WHERE id = ?", (int(rule_id),)).fetchone()
    if not existing:
        raise AppError("Regra não encontrada.", 404)

    next_val = (0 if existing["active"] else 1) if active is None else (1 if active else 0)
    db.execute("UPDATE reminder_rules SET active = ? WHERE id = ?", (next_val, int(rule_id)))
    db.commit()
    return {**dict(existing), "active": bool(next_val)}


def delete_rule(db: sqlite3.Connection, rule_id: int) -> dict[str, Any]:
    """Delete a reminder rule by ID."""
    existing = db.execute("SELECT id FROM reminder_rules WHERE id = ?", (int(rule_id),)).fetchone()
    if not existing:
        raise AppError("Regra não encontrada.", 404)
    db.execute("DELETE FROM reminder_rules WHERE id = ?", (int(rule_id),))
    db.commit()
    return {"deleted": True, "id": int(rule_id)}
