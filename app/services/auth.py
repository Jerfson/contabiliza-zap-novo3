"""Authentication and session management service."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import quote

from app.core.errors import AppError

SESSION_COOKIE_NAME = "balcao_session"
SESSION_TTL_SECONDS = 24 * 60 * 60
RATE_LIMIT_MAX_ATTEMPTS = 5
RATE_LIMIT_WINDOW_SECONDS = 15 * 60

_login_attempts: dict[str, dict[str, Any]] = {}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat().replace("+00:00", "Z")


def hash_password(password: str) -> str:
    """Hash a password with scrypt using a 16-byte hex salt (Node-compatible)."""
    salt = secrets.token_hex(16)
    derived = hashlib.scrypt(
        str(password).encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=16384,
        r=8,
        p=1,
        dklen=64,
    ).hex()
    return f"{salt}:{derived}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored scrypt hash in constant time."""
    parts = str(stored_hash or "").split(":", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return False
    salt, original_hex = parts
    try:
        original = bytes.fromhex(original_hex)
    except ValueError:
        return False
    derived = hashlib.scrypt(
        str(password).encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=16384,
        r=8,
        p=1,
        dklen=64,
    )
    if len(derived) != len(original):
        return False
    return hmac.compare_digest(derived, original)


def build_session_cookie(
    token: str,
    max_age_seconds: int = SESSION_TTL_SECONDS,
    secure: bool = False,
) -> str:
    """Build Set-Cookie header value for session cookie."""
    parts = [
        f"{SESSION_COOKIE_NAME}={quote(token, safe='')}",
        "HttpOnly",
        "SameSite=Lax",
        "Path=/",
        f"Max-Age={max_age_seconds}",
    ]
    if secure:
        parts.append("Secure")
    return "; ".join(parts)


def has_configured_user(db: sqlite3.Connection) -> bool:
    """Return True if at least one admin user is configured."""
    count = db.execute("SELECT COUNT(*) AS count FROM auth_users").fetchone()["count"]
    return count > 0


def _create_session_record(db: sqlite3.Connection, user_id: int) -> dict[str, str]:
    token = secrets.token_hex(32)
    now = _utc_now()
    created_at = _iso(now)
    expires_at = _iso(now + timedelta(seconds=SESSION_TTL_SECONDS))
    db.execute(
        """
        INSERT INTO auth_sessions (token, user_id, expires_at, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (token, user_id, expires_at, created_at),
    )
    db.commit()
    return {"token": token, "expires_at": expires_at}


def setup_initial_user(db: sqlite3.Connection, *, username: str, password: str) -> dict[str, Any]:
    """Create the initial admin user and open a session."""
    if has_configured_user(db):
        raise AppError("A conta administrativa já foi configurada.", 409)

    clean_user = str(username or "").strip()
    clean_pass = str(password or "")

    if len(clean_user) < 3:
        raise AppError("Informe um nome de usuário com pelo menos 3 caracteres.", 400)
    if len(clean_pass) < 8:
        raise AppError("A senha deve ter pelo menos 8 caracteres.", 400)

    now = _iso(_utc_now())
    password_hash = hash_password(clean_pass)
    cur = db.execute(
        """
        INSERT INTO auth_users (username, password_hash, created_at, updated_at)
        VALUES (?, ?, ?, ?)
        """,
        (clean_user, password_hash, now, now),
    )
    db.commit()

    user_id = int(cur.lastrowid)
    session = _create_session_record(db, user_id)
    return {
        "userId": user_id,
        "username": clean_user,
        "token": session["token"],
        "expiresAt": session["expires_at"],
    }


def _check_rate_limit(client_key: str) -> None:
    now = time.monotonic()
    entry = _login_attempts.get(client_key)
    if not entry:
        return
    if now - entry["first_attempt_at"] > RATE_LIMIT_WINDOW_SECONDS:
        _login_attempts.pop(client_key, None)
        return
    if entry["count"] >= RATE_LIMIT_MAX_ATTEMPTS:
        raise AppError(
            "Muitas tentativas inválidas. Aguarde alguns minutos antes de tentar novamente.",
            429,
        )


def _record_failed_attempt(client_key: str) -> None:
    now = time.monotonic()
    entry = _login_attempts.get(client_key)
    if not entry or now - entry["first_attempt_at"] > RATE_LIMIT_WINDOW_SECONDS:
        _login_attempts[client_key] = {"count": 1, "first_attempt_at": now}
    else:
        entry["count"] += 1


def clear_rate_limit_for_tests() -> None:
    """Clear in-memory rate limit state (for tests)."""
    _login_attempts.clear()


def login(
    db: sqlite3.Connection,
    *,
    username: str,
    password: str,
    client_key: str = "local",
) -> dict[str, Any]:
    """Authenticate an existing admin user with rate limiting."""
    if not has_configured_user(db):
        raise AppError("Configuração inicial pendente. Cadastre o usuário administrativo primeiro.", 400)

    _check_rate_limit(client_key)

    clean_user = str(username or "").strip()
    clean_pass = str(password or "")
    user = db.execute(
        "SELECT id, username, password_hash FROM auth_users WHERE username = ?",
        (clean_user,),
    ).fetchone()

    if not user or not verify_password(clean_pass, user["password_hash"]):
        _record_failed_attempt(client_key)
        raise AppError("Usuário ou senha inválidos.", 401)

    _login_attempts.pop(client_key, None)
    session = _create_session_record(db, user["id"])
    return {
        "userId": user["id"],
        "username": user["username"],
        "token": session["token"],
        "expiresAt": session["expires_at"],
    }


def get_session(db: sqlite3.Connection, token: str | None) -> dict[str, Any] | None:
    """Retrieve a valid session by token, deleting it if expired."""
    if not token:
        return None

    row = db.execute(
        """
        SELECT s.token, s.user_id, s.expires_at, u.username
        FROM auth_sessions s
        JOIN auth_users u ON u.id = s.user_id
        WHERE s.token = ?
        """,
        (str(token),),
    ).fetchone()
    if not row:
        return None

    expires_dt = datetime.fromisoformat(row["expires_at"].replace("Z", "+00:00"))
    if expires_dt <= _utc_now():
        db.execute("DELETE FROM auth_sessions WHERE token = ?", (row["token"],))
        db.commit()
        return None

    return {
        "token": row["token"],
        "userId": row["user_id"],
        "username": row["username"],
        "expiresAt": row["expires_at"],
    }


def logout(db: sqlite3.Connection, token: str | None) -> dict[str, bool]:
    """Delete a session token."""
    if not token:
        return {"ok": True}
    db.execute("DELETE FROM auth_sessions WHERE token = ?", (str(token),))
    db.commit()
    return {"ok": True}


def change_password(
    db: sqlite3.Connection,
    user_id: int,
    *,
    current_password: str,
    new_password: str,
) -> dict[str, bool]:
    """Change password for an authenticated user."""
    user = db.execute(
        "SELECT id, password_hash FROM auth_users WHERE id = ?",
        (int(user_id),),
    ).fetchone()
    if not user:
        raise AppError("Usuário não encontrado.", 404)

    if not verify_password(str(current_password or ""), user["password_hash"]):
        raise AppError("Senha atual incorreta.", 400)

    next_pass = str(new_password or "")
    if len(next_pass) < 8:
        raise AppError("A nova senha deve ter pelo menos 8 caracteres.", 400)

    now = _utc_now()
    db.execute(
        "UPDATE auth_users SET password_hash = ?, updated_at = ? WHERE id = ?",
        (hash_password(next_pass), _iso(now), int(user_id)),
    )
    db.commit()
    return {"ok": True}
