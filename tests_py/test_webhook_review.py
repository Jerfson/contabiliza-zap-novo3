"""Tests for 012-webhook-evolution-conferencia (Evolution webhook + in_review + reject)."""

from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.clients import create_client


class SpyWhatsappProvider:
    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    async def send(self, *, client: dict, message: str, category: str = "") -> dict:
        self.sent.append({"whatsapp": client["whatsapp"], "message": message, "category": category})
        return {"ok": True, "channel": "evolution_api"}


def _setup_app():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    wa = SpyWhatsappProvider()
    client_api = TestClient(create_app(db=db, provider=wa))
    client_api.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    return db, wa, client_api


def test_evolution_webhook_attachment_secret_and_filters():
    db, _wa, client_api = _setup_app()
    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    comp = datetime.now().strftime("%Y-%m")

    # Configure webhook secret -> masked in GET /api/settings
    put_cfg = client_api.put("/api/settings", json={"evolution_webhook_secret": "segredo-123"}).json()
    assert put_cfg["has_evolution_webhook_secret"] is True
    assert put_cfg["evolution_webhook_secret_masked"] == "••••••••"

    # Invalid secret -> 401
    bad = client_api.post("/api/webhooks/evolution?secret=errado", json={"event": "messages.upsert", "data": {}})
    assert bad.status_code == 401

    # Text-only message -> ignored
    txt = client_api.post(
        "/api/webhooks/evolution?secret=segredo-123",
        json={
            "event": "messages.upsert",
            "data": {
                "key": {"remoteJid": "5511999990001@s.whatsapp.net", "fromMe": False},
                "message": {"conversation": "Bom dia!"},
            },
        },
    )
    assert txt.status_code == 200
    assert txt.json()["processed"] == 0
    assert client_api.get(f"/api/receipts?competence={comp}").json()["summary"]["in_review"] == 0

    # fromMe=True with attachment -> ignored
    self_msg = client_api.post(
        "/api/webhooks/evolution",
        headers={"x-webhook-secret": "segredo-123"},
        json={
            "event": "messages.upsert",
            "data": {
                "key": {"remoteJid": "5511999990001@s.whatsapp.net", "fromMe": True},
                "message": {"documentMessage": {"fileName": "guia.pdf"}},
            },
        },
    )
    assert self_msg.status_code == 200
    assert self_msg.json()["processed"] == 0

    # Valid attachment from client (also test 12-digit Brazilian JID without 9th digit) -> moves to in_review
    ok_msg = client_api.post(
        "/api/webhooks/evolution",
        headers={"x-webhook-secret": "segredo-123"},
        json={
            "event": "messages.upsert",
            "data": {
                "key": {"remoteJid": "551199990001@s.whatsapp.net", "fromMe": False},
                "message": {"documentMessage": {"fileName": "extrato.pdf"}},
            },
        },
    )
    assert ok_msg.status_code == 200
    assert ok_msg.json()["updated_clients"] == [c1["id"]]

    rec = client_api.get(f"/api/receipts?competence={comp}&status=in_review").json()
    assert rec["summary"]["in_review"] == 1
    assert "extrato.pdf" in rec["items"][0]["notes"]

    # Approve as received, then another webhook attachment must NOT downgrade to in_review
    client_api.put(f"/api/receipts/{c1['id']}", json={"competence": comp})
    again = client_api.post(
        "/api/webhooks/evolution?secret=segredo-123",
        json={
            "event": "messages.upsert",
            "data": {
                "key": {"remoteJid": "5511999990001@s.whatsapp.net", "fromMe": False},
                "message": {"imageMessage": {}},
            },
        },
    )
    assert again.json()["updated_clients"] == []
    assert client_api.get(f"/api/receipts?competence={comp}").json()["summary"]["received"] == 1


def test_reject_in_review_with_and_without_notification():
    db, wa, client_api = _setup_app()
    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    comp = datetime.now().strftime("%Y-%m")

    # Put client in_review via webhook
    client_api.post(
        "/api/webhooks/evolution",
        json={
            "event": "messages.upsert",
            "data": {
                "key": {"remoteJid": "5511999990001@s.whatsapp.net", "fromMe": False},
                "message": {"imageMessage": {}},
            },
        },
    )

    # Reject without notify
    r1 = client_api.post(f"/api/receipts/{c1['id']}/reject", json={"competence": comp, "notify": False})
    assert r1.status_code == 200
    assert r1.json()["status"] == "pending"
    assert r1.json()["notified"] is False
    assert len(wa.sent) == 0

    # Put in_review again and reject WITH notify
    client_api.post(
        "/api/webhooks/evolution",
        json={
            "event": "messages.upsert",
            "data": {
                "key": {"remoteJid": "5511999990001@s.whatsapp.net", "fromMe": False},
                "message": {"documentMessage": {"fileName": "errado.pdf"}},
            },
        },
    )
    r2 = client_api.post(f"/api/receipts/{c1['id']}/reject", json={"competence": comp, "notify": True})
    assert r2.status_code == 200
    assert r2.json()["status"] == "pending"
    assert r2.json()["notified"] is True
    assert len(wa.sent) == 1
    assert "Ana" in wa.sent[0]["message"]


def test_webhook_uses_remote_jid_alt_when_remote_jid_is_lid():
    db, _wa, client_api = _setup_app()
    c1 = create_client(db, {"name": "Jerfson", "whatsapp": "98991557039"})
    comp = datetime.now().strftime("%Y-%m")

    res = client_api.post(
        "/api/webhooks/evolution",
        json={
            "event": "messages.upsert",
            "data": {
                "key": {
                    "remoteJid": "156552380068040@lid",
                    "remoteJidAlt": "5598991557039@s.whatsapp.net",
                    "fromMe": False,
                },
                "message": {"documentMessage": {"fileName": "comprovante.jpg"}},
            },
        },
    )
    assert res.status_code == 200
    assert res.json()["updated_clients"] == [c1["id"]]
    assert client_api.get(f"/api/receipts?competence={comp}").json()["summary"]["in_review"] == 1


def test_webhook_resolves_lid_without_remote_jid_alt_via_contacts(monkeypatch):
    db, _wa, client_api = _setup_app()
    c1 = create_client(db, {"name": "Jerfson", "whatsapp": "98991557039"})
    from app.services.settings import update_settings

    update_settings(
        db,
        {
            "evolution_url": "http://127.0.0.1:50120",
            "evolution_instance": "contabilizazap",
            "evolution_api_key": "secret-key",
        },
    )

    class _FakeResp:
        status_code = 200

        def json(self):
            return [
                {
                    "remoteJid": "64188454023354@lid",
                    "pushName": "Outro Nome",
                    "profilePicUrl": "https://pps.whatsapp.net/v/t61.24694-24/photo123.jpg?oh=aaa",
                },
                {
                    "remoteJid": "559891557039@s.whatsapp.net",
                    "pushName": "Outro Nome",
                    "profilePicUrl": "https://pps.whatsapp.net/v/t61.24694-24/photo123.jpg?oh=bbb",
                },
            ]

    monkeypatch.setattr("app.services.webhook.httpx.post", lambda *args, **kwargs: _FakeResp())

    comp = datetime.now().strftime("%Y-%m")
    res = client_api.post(
        "/api/webhooks/evolution",
        json={
            "event": "messages.upsert",
            "data": {
                "key": {
                    "remoteJid": "64188454023354@lid",
                    "fromMe": False,
                },
                "message": {"documentMessage": {"fileName": "comprovante.jpeg"}},
            },
        },
    )
    assert res.status_code == 200
    assert res.json()["updated_clients"] == [c1["id"]]
    assert client_api.get(f"/api/receipts?competence={comp}").json()["summary"]["in_review"] == 1
