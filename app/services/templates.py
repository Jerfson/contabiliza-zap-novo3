"""Message template rendering and CRUD service."""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from typing import Any

from app.core.errors import AppError

TEMPLATE_CATEGORIES = ("maquininha", "imposto", "aviso")
SUPPORTED_VARIABLES = ("nome", "empresa", "competencia", "vencimento", "tipo")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def render_template(body: str, vars_map: dict[str, Any] | None = None) -> dict[str, Any]:
    """Interpolate {{key}} placeholders deterministically without eval."""
    source = str(body or "")
    variables = vars_map or {}
    unknown: list[str] = []
    seen_unknown: set[str] = set()

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        norm = key.lower()
        if norm not in SUPPORTED_VARIABLES:
            if key not in seen_unknown:
                seen_unknown.add(key)
                unknown.append(key)
            return match.group(0)
        val = variables.get(norm)
        return str(val).strip() if val is not None else ""

    replaced = re.sub(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", _replace, source)
    lines = [re.sub(r"[ \t]{2,}", " ", line).rstrip() for line in replaced.split("\n")]
    text = "\n".join(lines).strip()
    return {"text": text, "unknownVars": unknown}


def list_templates(db: sqlite3.Connection, *, category: str = "") -> list[dict[str, Any]]:
    """List templates optionally filtered by category."""
    if category and category in TEMPLATE_CATEGORIES:
        rows = db.execute(
            "SELECT * FROM templates WHERE category = ? ORDER BY id ASC",
            (category,),
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM templates ORDER BY category ASC, id ASC").fetchall()
    return [dict(r) for r in rows]


def get_template_by_id(db: sqlite3.Connection, template_id: int) -> dict[str, Any] | None:
    """Fetch a template by ID."""
    row = db.execute("SELECT * FROM templates WHERE id = ?", (int(template_id),)).fetchone()
    return dict(row) if row else None


def create_template(db: sqlite3.Connection, payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new message template."""
    data = payload or {}
    title = str(data.get("title") or "").strip()
    category = str(data.get("category") or "").strip()
    body = str(data.get("body") or "").strip()

    if not title:
        raise AppError("O título do template é obrigatório.", 400)
    if category not in TEMPLATE_CATEGORIES:
        raise AppError("Categoria inválida. Use: maquininha, imposto ou aviso.", 400)
    if not body:
        raise AppError("O corpo da mensagem é obrigatório.", 400)

    now = _utc_now_iso()
    cur = db.execute(
        """
        INSERT INTO templates (title, category, body, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, category, body, now, now),
    )
    db.commit()
    created = get_template_by_id(db, cur.lastrowid)
    assert created is not None
    return created


def update_template(db: sqlite3.Connection, template_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    """Update an existing template."""
    current = get_template_by_id(db, template_id)
    if not current:
        raise AppError("Template não encontrado.", 404)

    data = payload or {}
    title = str(data["title"]).strip() if data.get("title") is not None else current["title"]
    category = str(data["category"]).strip() if data.get("category") is not None else current["category"]
    body = str(data["body"]).strip() if data.get("body") is not None else current["body"]

    if not title:
        raise AppError("O título do template é obrigatório.", 400)
    if category not in TEMPLATE_CATEGORIES:
        raise AppError("Categoria inválida. Use: maquininha, imposto ou aviso.", 400)
    if not body:
        raise AppError("O corpo da mensagem é obrigatório.", 400)

    now = _utc_now_iso()
    db.execute(
        """
        UPDATE templates
        SET title = ?, category = ?, body = ?, updated_at = ?
        WHERE id = ?
        """,
        (title, category, body, now, int(template_id)),
    )
    db.commit()
    updated = get_template_by_id(db, template_id)
    assert updated is not None
    return updated


def delete_template(db: sqlite3.Connection, template_id: int) -> dict[str, Any]:
    """Delete a template if not referenced by any reminder rule."""
    current = get_template_by_id(db, template_id)
    if not current:
        raise AppError("Template não encontrado.", 404)

    rules_using = db.execute(
        "SELECT COUNT(*) AS count FROM reminder_rules WHERE template_id = ?",
        (int(template_id),),
    ).fetchone()["count"]
    if rules_using > 0:
        raise AppError(
            "Este template está vinculado a uma regra automática. Remova ou altere a regra antes.",
            409,
        )

    db.execute("DELETE FROM templates WHERE id = ?", (int(template_id),))
    db.commit()
    return {"deleted": True, "id": int(template_id)}
