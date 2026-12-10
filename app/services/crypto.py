"""Local secret encryption at rest using Windows DPAPI."""

from __future__ import annotations

import base64
import hashlib
import os
import sys

DPAPI_PREFIX = "dpapi:v1:"
FALLBACK_PREFIX = "local:v1:"


def is_encrypted(value: str | None) -> bool:
    """Return True if value already carries a supported encryption prefix."""
    if not value:
        return False
    return value.startswith(DPAPI_PREFIX) or value.startswith(FALLBACK_PREFIX)


def _dpapi_protect(data: bytes) -> bytes:
    import ctypes
    from ctypes import wintypes

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]

    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32

    in_buffer = (ctypes.c_byte * len(data)).from_buffer_copy(data)
    in_blob = DATA_BLOB(len(data), in_buffer)
    out_blob = DATA_BLOB()

    if not crypt32.CryptProtectData(
        ctypes.byref(in_blob),
        "ContabilizaZapSecret",
        None,
        None,
        None,
        0,
        ctypes.byref(out_blob),
    ):
        raise ctypes.WinError()

    try:
        return ctypes.string_at(out_blob.pbData, out_blob.cbData)
    finally:
        kernel32.LocalFree(out_blob.pbData)


def _dpapi_unprotect(data: bytes) -> bytes:
    import ctypes
    from ctypes import wintypes

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]

    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32

    in_buffer = (ctypes.c_byte * len(data)).from_buffer_copy(data)
    in_blob = DATA_BLOB(len(data), in_buffer)
    out_blob = DATA_BLOB()

    if not crypt32.CryptUnprotectData(
        ctypes.byref(in_blob),
        None,
        None,
        None,
        None,
        0,
        ctypes.byref(out_blob),
    ):
        raise ctypes.WinError()

    try:
        return ctypes.string_at(out_blob.pbData, out_blob.cbData)
    finally:
        kernel32.LocalFree(out_blob.pbData)


def _fallback_fernet():
    from cryptography.fernet import Fernet

    seed = os.environ.get("CONTABILIZAZAP_TEST_CRYPTO_KEY", "contabilizazap-local-fallback")
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(plaintext: str | None) -> str:
    """Encrypt a secret string using Windows DPAPI (or non-Windows fallback)."""
    if not plaintext:
        return ""
    if is_encrypted(plaintext):
        return plaintext

    raw = plaintext.encode("utf-8")
    if sys.platform == "win32" and os.environ.get("CONTABILIZAZAP_FORCE_FALLBACK_CRYPTO") != "1":
        protected = _dpapi_protect(raw)
        return DPAPI_PREFIX + base64.b64encode(protected).decode("ascii")

    token = _fallback_fernet().encrypt(raw)
    return FALLBACK_PREFIX + token.decode("ascii")


def decrypt_secret(ciphertext: str | None) -> str:
    """Decrypt a DPAPI/fallback secret, returning legacy plaintext as-is."""
    if not ciphertext:
        return ""

    if ciphertext.startswith(DPAPI_PREFIX):
        if sys.platform != "win32":
            raise ValueError("Segredo DPAPI só pode ser decifrado no Windows.")
        raw = base64.b64decode(ciphertext[len(DPAPI_PREFIX) :])
        return _dpapi_unprotect(raw).decode("utf-8")

    if ciphertext.startswith(FALLBACK_PREFIX):
        token = ciphertext[len(FALLBACK_PREFIX) :].encode("ascii")
        return _fallback_fernet().decrypt(token).decode("utf-8")

    return ciphertext
