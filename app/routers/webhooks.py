"""Public webhook routes for external integrations (Evolution API)."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Header, Query, Request

from app.core.deps import get_db
from app.services.webhook import process_evolution_webhook, verify_webhook_secret

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("/evolution")
async def post_evolution_webhook(
    request: Request,
    secret: str = Query(default=""),
    x_webhook_secret: str | None = Header(default=None),
    apikey: str | None = Header(default=None),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    provided = secret or x_webhook_secret or apikey or ""
    verify_webhook_secret(db, provided)
    payload = await request.json()
    return process_evolution_webhook(db, payload if isinstance(payload, dict) else {})
