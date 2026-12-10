"""Message template routes."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from app.core.deps import get_db, require_session
from app.schemas.templates import (
    TemplateCreate,
    TemplatePreviewRequest,
    TemplateUpdate,
)
from app.services.templates import (
    create_template,
    delete_template,
    list_templates,
    render_template,
    update_template,
)

router = APIRouter(
    prefix="/api/templates",
    tags=["templates"],
    dependencies=[Depends(require_session)],
)


@router.get("")
def get_templates(
    category: str = "",
    db: sqlite3.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_templates(db, category=category)


@router.post("", status_code=201)
def post_template(
    body: TemplateCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return create_template(db, body.model_dump())


@router.post("/preview")
def preview_template_route(body: TemplatePreviewRequest) -> dict[str, Any]:
    return render_template(body.body, body.vars)


@router.put("/{template_id}")
def put_template(
    template_id: int,
    body: TemplateUpdate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return update_template(db, template_id, body.model_dump(exclude_unset=True))


@router.delete("/{template_id}")
def remove_template(
    template_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return delete_template(db, template_id)
