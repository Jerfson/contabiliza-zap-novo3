"""Parity tests for 04-providers-settings.feature."""

from __future__ import annotations

import asyncio

import httpx
from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.provider import EvolutionWhatsappProvider
from app.services.smtp import SmtpEmailProvider


def test_evolution_provider_mock():
    def handler(request: httpx.Request) -> httpx.Response:
        if "connectionState" in str(request.url):
            return httpx.Response(200, json={"instance": {"state": "open"}})
        if "sendText" in str(request.url):
            return httpx.Response(200, json={"key": {"id": "123"}})
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    evo = EvolutionWhatsappProvider(
        base_url="https://evo.example.com",
        instance="contabil",
        api_key="secret",
        client_factory=lambda: httpx.AsyncClient(transport=transport),
    )

    conn = asyncio.run(evo.test_connection())
    assert conn["ok"] is True
    assert conn["state"] == "open"

    send = asyncio.run(evo.send(client={"whatsapp": "5511999990000"}, message="Olá"))
    assert send["ok"] is True
    assert send["channel"] == "evolution_api"


def test_smtp_provider_validation_and_mock():
    class FakeSmtp:
        def __init__(self, **_kwargs):
            self.sent = []

        def ehlo(self):
            return (250, b"OK")

        def starttls(self, **_kwargs):
            return (220, b"Ready")

        def login(self, _user, _pwd):
            return (235, b"Auth OK")

        def send_message(self, msg):
            self.sent.append(msg)

        def quit(self):
            return (221, b"Bye")

        def close(self):
            pass

    fake = FakeSmtp()
    smtp = SmtpEmailProvider(
        host="smtp.example.com",
        port=587,
        secure="starttls",
        user="user@example.com",
        password="secret",
        from_addr="no-reply@example.com",
        smtp_factory=lambda **_kw: fake,
    )

    assert asyncio.run(smtp.test_connection())["ok"] is True
    assert asyncio.run(smtp.send(client={"email": ""}, message="Oi"))["ok"] is False
    assert asyncio.run(smtp.send(client={"email": "cliente@empresa.com"}, message="Oi", subject="Teste"))["ok"] is True
    assert len(fake.sent) == 1


def test_settings_secret_masking_and_preservation():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))
    client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    put1 = client.put(
        "/api/settings",
        json={
            "provider_mode": "evolution",
            "evolution_url": "https://evo.local/",
            "evolution_instance": "main",
            "evolution_api_key": "my-secret-key",
            "smtp_enabled": True,
            "smtp_host": "smtp.local",
            "smtp_password": "smtp-secret",
            "smtp_from": "a@b.com",
        },
    ).json()
    assert put1["has_evolution_api_key"] is True
    assert put1["evolution_api_key_masked"] == "••••••••"
    assert put1["has_smtp_password"] is True

    put2 = client.put(
        "/api/settings",
        json={"evolution_instance": "main2", "evolution_api_key": "", "smtp_password": ""},
    ).json()
    assert put2["evolution_instance"] == "main2"
    assert put2["has_evolution_api_key"] is True
    assert put2["has_smtp_password"] is True


def test_evolution_connect_auto_create_logout_and_webhook():
    import json
    import pytest
    from app.core.errors import AppError

    captured_webhook: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if "connectionState" in url:
            return httpx.Response(404, json={"message": "Not found"})
        if "instance/create" in url:
            return httpx.Response(201, json={"qrcode": {"base64": "data:image/png;base64,AAA", "code": "QR1"}})
        if "instance/logout" in url:
            return httpx.Response(200, json={"status": "SUCCESS"})
        if "webhook/set" in url:
            captured_webhook.update(json.loads(request.content.decode("utf-8")))
            return httpx.Response(200, json={"webhook": {"enabled": True}})
        return httpx.Response(404)

    evo = EvolutionWhatsappProvider(
        base_url="https://evo.example.com",
        instance="contabil",
        api_key="secret",
        client_factory=lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    conn = asyncio.run(evo.connect_instance())
    assert conn["ok"] is True
    assert conn["state"] == "connecting"
    assert conn["qrcode_base64"].startswith("data:image/png;base64,")

    wh = asyncio.run(evo.set_webhook(webhook_url="http://host.docker.internal:3000/api/webhooks/evolution", webhook_secret="tok"))
    assert wh["ok"] is True
    assert "secret=tok" in captured_webhook["webhook"]["url"]
    assert "MESSAGES_UPSERT" in captured_webhook["webhook"]["events"]

    out = asyncio.run(evo.logout_instance())
    assert out["ok"] is True
    assert out["state"] == "close"

    unconfigured = EvolutionWhatsappProvider()
    with pytest.raises(AppError):
        asyncio.run(unconfigured.connect_instance())
