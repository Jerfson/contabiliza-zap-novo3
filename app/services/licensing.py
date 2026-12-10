"""Offline Ed25519 licensing bound to machine Hardware ID (HWID)."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from app.core.errors import AppError
from app.services.crypto import decrypt_secret, encrypt_secret

LICENSE_PREFIX = "CZ1"
LICENSE_SETTING_KEY = "license_token"

# Default public key (base64 raw Ed25519 32 bytes). Can be overridden via
# CONTABILIZAZAP_LICENSE_PUBKEY_B64 or replaced during commercial build.
DEFAULT_PUBLIC_KEY_B64 = "DsWcDsK0O1e/d/U1td7+dJNkJcS1XDyRzTD3d1+n6Hc="


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode((data + padding).encode("ascii"))


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def get_machine_hwid() -> str:
    """Return a stable hardware identifier formatted as XXXX-XXXX-XXXX-XXXX."""
    override = os.environ.get("CONTABILIZAZAP_TEST_HWID", "").strip()
    if override:
        return override

    parts: list[str] = []
    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Cryptography",
                0,
                winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
            ) as key:
                guid, _ = winreg.QueryValueEx(key, "MachineGuid")
                if guid:
                    parts.append(str(guid).strip())
        except OSError:
            pass

    if not parts:
        import uuid

        parts.append(str(uuid.getnode()))

    parts.append(os.environ.get("COMPUTERNAME", "") or os.environ.get("HOSTNAME", ""))
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest().upper()[:16]
    return f"{digest[0:4]}-{digest[4:8]}-{digest[8:12]}-{digest[12:16]}"


def is_license_enforced() -> bool:
    """Return True when license verification must gate API access."""
    flag = os.environ.get("CONTABILIZAZAP_ENFORCE_LICENSE", "").strip()
    if flag == "1":
        return True
    if flag == "0":
        return False
    return getattr(sys, "frozen", False) or os.environ.get("CONTABILIZAZAP_DESKTOP_MODE") == "1"


def _load_public_key(public_key_b64: str | None = None) -> Ed25519PublicKey:
    b64 = (
        public_key_b64
        or os.environ.get("CONTABILIZAZAP_LICENSE_PUBKEY_B64", "").strip()
        or DEFAULT_PUBLIC_KEY_B64
    )
    raw = base64.b64decode(b64)
    return Ed25519PublicKey.from_public_bytes(raw)


def sign_license_payload(payload: dict[str, Any], private_key_pem: bytes) -> str:
    """Sign a license payload dictionary and return a CZ1.<payload>.<sig> token."""
    private_key = serialization.load_pem_private_key(private_key_pem, password=None)
    if not isinstance(private_key, Ed25519PrivateKey):
        raise ValueError("Chave privada deve ser Ed25519.")

    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    payload_b64 = _b64url_encode(payload_bytes)
    sig_bytes = private_key.sign(payload_b64.encode("ascii"))
    sig_b64 = _b64url_encode(sig_bytes)
    return f"{LICENSE_PREFIX}.{payload_b64}.{sig_b64}"


def _normalize_license_key(license_key: str) -> str:
    """Strip all whitespace/newlines from pasted license tokens."""
    return "".join((license_key or "").split())


def verify_license_key(
    license_key: str,
    *,
    expected_hwid: str | None = None,
    public_key_b64: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Validate an offline CZ1 license key against signature, HWID, and expiration."""
    token = _normalize_license_key(license_key)
    segments = token.split(".")
    if len(segments) != 3 or segments[0] != LICENSE_PREFIX:
        raise AppError("Formato de chave de licença inválido.", 400)

    _, payload_b64, sig_b64 = segments
    try:
        public_key = _load_public_key(public_key_b64)
        sig_bytes = _b64url_decode(sig_b64)
        public_key.verify(sig_bytes, payload_b64.encode("ascii"))
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except (InvalidSignature, ValueError, json.JSONDecodeError) as exc:
        raise AppError("Chave de licença inválida ou corrompida.", 400) from exc

    target_hwid = expected_hwid or get_machine_hwid()
    if str(payload.get("hwid") or "").strip().upper() != target_hwid.upper():
        raise AppError("Esta licença pertence a outro computador (HWID divergente).", 400)

    expires_at = payload.get("expires_at")
    if expires_at:
        try:
            exp_dt = datetime.fromisoformat(str(expires_at).replace("Z", "+00:00"))
        except ValueError as exc:
            raise AppError("Data de expiração da licença inválida.", 400) from exc
        current_dt = now or _utc_now()
        if current_dt > exp_dt:
            raise AppError("Licença de teste expirada.", 400)

    return {
        "active": True,
        "hwid": target_hwid,
        "license_type": payload.get("type") or ("trial" if expires_at else "lifetime"),
        "licensee": str(payload.get("licensee") or "Cliente Licenciado"),
        "expires_at": expires_at,
        "reason": None,
    }


def get_license_status(
    db: sqlite3.Connection,
    *,
    expected_hwid: str | None = None,
    public_key_b64: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Read stored license from SQLite and return current validation status."""
    hwid = expected_hwid or get_machine_hwid()
    row = db.execute(
        "SELECT value FROM app_settings WHERE key = ?",
        (LICENSE_SETTING_KEY,),
    ).fetchone()

    if not row or not row["value"]:
        return {
            "active": False,
            "hwid": hwid,
            "license_type": None,
            "licensee": None,
            "expires_at": None,
            "reason": "Licença não encontrada para esta máquina.",
        }

    try:
        token = decrypt_secret(row["value"])
        return verify_license_key(
            token,
            expected_hwid=hwid,
            public_key_b64=public_key_b64,
            now=now,
        )
    except AppError as exc:
        return {
            "active": False,
            "hwid": hwid,
            "license_type": None,
            "licensee": None,
            "expires_at": None,
            "reason": exc.message,
        }


def activate_license(
    db: sqlite3.Connection,
    license_key: str,
    *,
    expected_hwid: str | None = None,
    public_key_b64: str | None = None,
) -> dict[str, Any]:
    """Validate and persist a license key in app_settings."""
    status = verify_license_key(
        license_key,
        expected_hwid=expected_hwid,
        public_key_b64=public_key_b64,
    )
    encrypted = encrypt_secret(_normalize_license_key(license_key))
    now_iso = _utc_now().isoformat().replace("+00:00", "Z")
    db.execute(
        """
        INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
        """,
        (LICENSE_SETTING_KEY, encrypted, now_iso),
    )
    db.commit()
    return status
