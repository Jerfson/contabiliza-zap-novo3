"""Tests for DPAPI/local encryption at rest and desktop data path resolution."""

from __future__ import annotations

from pathlib import Path

from app.core.db import open_database, resolve_data_dir
from app.services.crypto import decrypt_secret, encrypt_secret, is_encrypted
from app.services.settings import get_public_settings, get_raw_settings, update_settings


def test_encrypt_and_decrypt_secret_roundtrip() -> None:
    plain = "super-secret-evo-key-123"
    enc = encrypt_secret(plain)
    assert enc != plain
    assert is_encrypted(enc)
    assert decrypt_secret(enc) == plain
    # Re-encrypting an already-encrypted value is idempotent
    assert encrypt_secret(enc) == enc


def test_settings_encrypts_secrets_in_sqlite_and_reads_plaintext_legacy() -> None:
    db = open_database(":memory:")
    update_settings(
        db,
        {
            "provider_mode": "evolution",
            "evolution_url": "http://127.0.0.1:8080",
            "evolution_instance": "contabilizazap",
            "evolution_api_key": "evo-secret-xyz",
            "evolution_webhook_secret": "wh-secret-abc",
            "smtp_password": "smtp-secret-password",
        },
    )

    # Raw DB rows must not contain plaintext secrets
    rows = {r["key"]: r["value"] for r in db.execute("SELECT key, value FROM app_settings").fetchall()}
    assert rows["evolution_api_key"] != "evo-secret-xyz"
    assert is_encrypted(rows["evolution_api_key"])
    assert rows["evolution_webhook_secret"] != "wh-secret-abc"
    assert is_encrypted(rows["evolution_webhook_secret"])
    assert rows["smtp_password"] != "smtp-secret-password"
    assert is_encrypted(rows["smtp_password"])

    # Raw settings service decrypts transparently for internal usage
    raw = get_raw_settings(db)
    assert raw["evolution_api_key"] == "evo-secret-xyz"
    assert raw["evolution_webhook_secret"] == "wh-secret-abc"
    assert raw["smtp_password"] == "smtp-secret-password"

    # Public settings still mask secrets
    pub = get_public_settings(db)
    assert pub["has_evolution_api_key"] is True
    assert pub["evolution_api_key_masked"] == "••••••••"

    # Legacy plaintext row in SQLite is still readable transparently
    db.execute(
        "UPDATE app_settings SET value = ? WHERE key = 'smtp_password'",
        ("legacy-plain-pass",),
    )
    db.commit()
    assert get_raw_settings(db)["smtp_password"] == "legacy-plain-pass"


def test_resolve_data_dir_respects_env_and_desktop_mode(monkeypatch, tmp_path: Path) -> None:
    custom = tmp_path / "custom_data"
    monkeypatch.setenv("CONTABILIZAZAP_DATA_DIR", str(custom))
    assert resolve_data_dir() == custom.resolve()

    monkeypatch.delenv("CONTABILIZAZAP_DATA_DIR", raising=False)
    monkeypatch.setenv("CONTABILIZAZAP_DESKTOP_MODE", "1")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert resolve_data_dir() == tmp_path / "ContabilizaZap" / "data"
