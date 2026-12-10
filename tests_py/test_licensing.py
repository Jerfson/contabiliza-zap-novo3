"""Tests for offline Ed25519 licensing bound to HWID."""

from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient

from app.core.db import open_database
from app.core.errors import AppError
from app.main import create_app
from app.services.licensing import (
    activate_license,
    get_license_status,
    sign_license_payload,
    verify_license_key,
)


def _make_keypair() -> tuple[bytes, str]:
    priv = Ed25519PrivateKey.generate()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_raw = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return priv_pem, base64.b64encode(pub_raw).decode("ascii")


def test_lifetime_and_trial_license_verification() -> None:
    priv_pem, pub_b64 = _make_keypair()
    hwid = "1111-2222-3333-4444"

    lifetime_key = sign_license_payload(
        {"hwid": hwid, "licensee": "Escritório Alfa", "type": "lifetime", "expires_at": None},
        priv_pem,
    )
    res = verify_license_key(lifetime_key, expected_hwid=hwid, public_key_b64=pub_b64)
    assert res["active"] is True
    assert res["license_type"] == "lifetime"
    assert res["licensee"] == "Escritório Alfa"

    # Mismatched HWID must fail
    with pytest.raises(AppError) as exc:
        verify_license_key(lifetime_key, expected_hwid="AAAA-BBBB-CCCC-DDDD", public_key_b64=pub_b64)
    assert exc.value.status_code == 400

    # Trial license (90 days) valid now, expired after 91 days
    now = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
    exp = (now + timedelta(days=90)).isoformat()
    trial_key = sign_license_payload(
        {"hwid": hwid, "licensee": "Amigo Teste", "type": "trial", "expires_at": exp},
        priv_pem,
    )
    trial_res = verify_license_key(trial_key, expected_hwid=hwid, public_key_b64=pub_b64, now=now)
    assert trial_res["active"] is True
    assert trial_res["license_type"] == "trial"

    with pytest.raises(AppError) as exc_exp:
        verify_license_key(
            trial_key,
            expected_hwid=hwid,
            public_key_b64=pub_b64,
            now=now + timedelta(days=91),
        )
    assert "expirada" in exc_exp.value.message.lower()


def test_license_api_enforcement_and_activation(monkeypatch) -> None:
    priv_pem, pub_b64 = _make_keypair()
    hwid = "ABCD-EF01-2345-6789"
    monkeypatch.setenv("CONTABILIZAZAP_TEST_HWID", hwid)
    monkeypatch.setenv("CONTABILIZAZAP_LICENSE_PUBKEY_B64", pub_b64)
    monkeypatch.setenv("CONTABILIZAZAP_ENFORCE_LICENSE", "1")

    db = open_database(":memory:")
    app = create_app(db=db)
    client = TestClient(app)

    # Without license: status is inactive and protected API returns 403
    r_status = client.get("/api/license/status")
    assert r_status.status_code == 200
    assert r_status.json()["active"] is False
    assert r_status.json()["hwid"] == hwid
    assert r_status.json()["enforced"] is True

    r_blocked = client.get("/api/clients")
    assert r_blocked.status_code == 403

    # Activate with valid key
    key = sign_license_payload(
        {"hwid": hwid, "licensee": "Contabilidade Beta", "type": "lifetime", "expires_at": None},
        priv_pem,
    )
    r_act = client.post("/api/license/activate", json={"license_key": key})
    assert r_act.status_code == 200
    assert r_act.json()["active"] is True
    assert get_license_status(db)["active"] is True

    # Now protected endpoint proceeds to normal auth check (401 without session, not 403)
    r_auth_check = client.get("/api/clients")
    assert r_auth_check.status_code == 401


def test_license_key_ignores_embedded_whitespace() -> None:
    priv_pem, pub_b64 = _make_keypair()
    hwid = "1111-2222-3333-4444"
    key = sign_license_payload(
        {"hwid": hwid, "licensee": "Com Espacos", "type": "trial", "expires_at": None},
        priv_pem,
    )
    mangled = f" {key[:20]}\n  {key[20:50]} \r\n   {key[50:]} "
    res = verify_license_key(mangled, expected_hwid=hwid, public_key_b64=pub_b64)
    assert res["active"] is True
