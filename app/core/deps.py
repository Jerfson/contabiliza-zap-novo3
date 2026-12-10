"""Shared FastAPI dependency injection providers."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import Depends, Request

from app.core.errors import AppError
from app.services.auth import SESSION_COOKIE_NAME, get_session
from app.services.licensing import get_license_status, is_license_enforced
from app.services.provider import resolve_active_provider
from app.services.smtp import resolve_active_email_provider


def get_db(request: Request) -> sqlite3.Connection:
    """Return the SQLite connection attached to app.state."""
    return request.app.state.db


def get_provider(request: Request) -> Any:
    """Return injected WhatsApp provider or resolve active provider from settings."""
    if request.app.state.provider is not None:
        return request.app.state.provider
    return resolve_active_provider(request.app.state.db)


def get_email_provider(request: Request) -> Any:
    """Return injected email provider or resolve active SMTP provider from settings."""
    if request.app.state.email_provider is not None:
        return request.app.state.email_provider
    return resolve_active_email_provider(request.app.state.db)


def is_secure_request(request: Request) -> bool:
    """Detect HTTPS from X-Forwarded-Proto or URL scheme."""
    return (
        request.headers.get("x-forwarded-proto") == "https"
        or request.url.scheme == "https"
    )


def get_optional_session(
    request: Request,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any] | None:
    """Return current session if cookie is valid, else None."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    return get_session(db, token)


def require_session(
    request: Request,
    session: dict[str, Any] | None = Depends(get_optional_session),
) -> dict[str, Any]:
    """Enforce active license (when enabled) and authenticated session on protected /api/* endpoints."""
    if is_license_enforced():
        status = get_license_status(request.app.state.db)
        if not status["active"]:
            raise AppError("Licença ausente, expirada ou inválida para este computador.", 403)
    if not session:
        raise AppError("Sessão expirada ou não autenticada.", 401)
    return session
