"""Parity tests for 01-auth.feature."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests


def test_auth_setup_login_logout_and_guard():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))

    status_res = client.get("/api/auth/status")
    assert status_res.status_code == 200
    assert status_res.json() == {"initialized": False, "authenticated": False, "username": None}

    assert client.get("/api/clients").status_code == 401

    setup_res = client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    assert setup_res.status_code == 201
    assert setup_res.json() == {"username": "admin", "authenticated": True}

    assert client.post("/api/auth/setup", json={"username": "admin2", "password": "password123"}).status_code == 409
    assert client.get("/api/clients").status_code == 200

    cp_res = client.post(
        "/api/auth/change-password",
        json={"currentPassword": "password123", "newPassword": "newpassword456"},
    )
    assert cp_res.status_code == 200

    out_res = client.post("/api/auth/logout")
    assert out_res.status_code == 200
    assert out_res.json() == {"authenticated": False}
    assert client.get("/api/clients").status_code == 401

    login_res = client.post("/api/auth/login", json={"username": "admin", "password": "newpassword456"})
    assert login_res.status_code == 200
    assert client.get("/api/clients").status_code == 200


def test_auth_rate_limit():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))

    client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    client.post("/api/auth/logout")

    for _ in range(5):
        res = client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
        assert res.status_code == 401

    blocked = client.post("/api/auth/login", json={"username": "admin", "password": "password123"})
    assert blocked.status_code == 429
    clear_rate_limit_for_tests()
