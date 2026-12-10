"""Authentication routes."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.core.deps import (
    get_db,
    get_optional_session,
    is_secure_request,
    require_session,
)
from app.schemas.auth import AuthCredentials, ChangePasswordRequest
from app.services.auth import (
    SESSION_COOKIE_NAME,
    build_session_cookie,
    change_password,
    has_configured_user,
    login,
    logout,
    setup_initial_user,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/status")
def auth_status(
    db: sqlite3.Connection = Depends(get_db),
    session: dict[str, Any] | None = Depends(get_optional_session),
) -> dict[str, Any]:
    return {
        "initialized": has_configured_user(db),
        "authenticated": bool(session),
        "username": session["username"] if session else None,
    }


@router.post("/setup")
def auth_setup(
    body: AuthCredentials,
    request: Request,
    db: sqlite3.Connection = Depends(get_db),
) -> JSONResponse:
    result = setup_initial_user(db, username=body.username, password=body.password)
    secure = is_secure_request(request)
    return JSONResponse(
        status_code=201,
        content={"username": result["username"], "authenticated": True},
        headers={"Set-Cookie": build_session_cookie(result["token"], secure=secure)},
    )


@router.post("/login")
def auth_login(
    body: AuthCredentials,
    request: Request,
    db: sqlite3.Connection = Depends(get_db),
) -> JSONResponse:
    client_host = request.client.host if request.client else "local"
    result = login(db, username=body.username, password=body.password, client_key=client_host)
    secure = is_secure_request(request)
    return JSONResponse(
        status_code=200,
        content={"username": result["username"], "authenticated": True},
        headers={"Set-Cookie": build_session_cookie(result["token"], secure=secure)},
    )


@router.post("/logout")
def auth_logout(
    request: Request,
    db: sqlite3.Connection = Depends(get_db),
) -> JSONResponse:
    logout(db, request.cookies.get(SESSION_COOKIE_NAME))
    secure = is_secure_request(request)
    return JSONResponse(
        status_code=200,
        content={"authenticated": False},
        headers={"Set-Cookie": build_session_cookie("", max_age_seconds=0, secure=secure)},
    )


@router.post("/change-password")
def auth_change_password(
    body: ChangePasswordRequest,
    db: sqlite3.Connection = Depends(get_db),
    session: dict[str, Any] = Depends(require_session),
) -> dict[str, bool]:
    return change_password(
        db,
        session["userId"],
        current_password=body.currentPassword,
        new_password=body.newPassword,
    )
