"""Tests for 010-reenvio-retry-falhas (individual, batch, and automatic scheduler retry)."""

from __future__ import annotations

import asyncio

from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.clients import create_client
from app.services.dispatcher import process_failed_retries


class ToggleableWhatsappProvider:
    """Test WhatsApp provider that can switch between failing and succeeding."""

    def __init__(self, *, should_fail: bool = True) -> None:
        self.should_fail = should_fail
        self.calls: list[dict[str, str]] = []

    async def send(self, *, client: dict, message: str, category: str = "") -> dict:
        self.calls.append({"whatsapp": client["whatsapp"], "message": message, "category": category})
        if self.should_fail:
            return {"ok": False, "channel": "evolution_api", "error": "Container offline"}
        return {"ok": True, "channel": "evolution_api"}


def _seed_failed_dispatch(client_api: TestClient, wa_provider: ToggleableWhatsappProvider):
    c1 = create_client(
        client_api.app.state.db,
        {"name": "Ana", "company": "Alpha", "whatsapp": "11999990001", "email": "ana@alpha.com"},
    )
    c2 = create_client(
        client_api.app.state.db,
        {"name": "Bruno", "company": "Beta", "whatsapp": "11999990002", "email": "bruno@beta.com"},
    )
    client_api.post(
        "/api/dispatch/adhoc",
        json={"custom_body": "Oi {{nome}}", "category": "aviso", "client_ids": [c1["id"], c2["id"]], "competence": "2026-11"},
    )
    return c1, c2


def test_individual_retry_and_negative_cases():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    wa = ToggleableWhatsappProvider(should_fail=True)
    client_api = TestClient(create_app(db=db, provider=wa))
    client_api.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    c1, c2 = _seed_failed_dispatch(client_api, wa)
    logs = client_api.get("/api/logs?status=falhou").json()
    assert len(logs) == 2
    assert all(log["retry_count"] == 0 for log in logs)

    log_c1 = next(log for log in logs if log["client_id"] == c1["id"])
    log_c2 = next(log for log in logs if log["client_id"] == c2["id"])

    # Provider comes back online -> individual retry succeeds
    wa.should_fail = False
    res = client_api.post(f"/api/logs/{log_c1['id']}/retry")
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["status"] == "enviado"
    assert body["retry_count"] == 1

    # Retrying an already-sent log must fail with 400
    dup = client_api.post(f"/api/logs/{log_c1['id']}/retry")
    assert dup.status_code == 400

    # Retrying a non-existent log must fail with 404
    missing = client_api.post("/api/logs/99999/retry")
    assert missing.status_code == 404

    # Retrying for an inactive client must fail with 400
    db.execute("UPDATE clients SET active = 0 WHERE id = ?", (c2["id"],))
    db.commit()
    inactive = client_api.post(f"/api/logs/{log_c2['id']}/retry")
    assert inactive.status_code == 400


def test_batch_retry_respects_filters_and_empty_state():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    wa = ToggleableWhatsappProvider(should_fail=True)
    client_api = TestClient(create_app(db=db, provider=wa))
    client_api.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    client_api.post("/api/dispatch/adhoc", json={"custom_body": "Nov", "category": "aviso", "client_ids": [c1["id"]]})
    client_api.post("/api/dispatch/adhoc", json={"custom_body": "Out", "category": "aviso", "client_ids": [c1["id"]]})
    db.execute("UPDATE dispatch_logs SET competence = '2026-10' WHERE rendered_message = 'Out'")
    db.execute("UPDATE dispatch_logs SET competence = '2026-11' WHERE rendered_message = 'Nov'")
    db.commit()

    wa.should_fail = False
    batch = client_api.post("/api/logs/retry-failed", json={"competence": "2026-11"}).json()
    assert batch["processed"] == 1
    assert batch["sent"] == 1
    assert batch["failed"] == 0

    # Competence 2026-10 must still be failed
    remaining = client_api.get("/api/logs?status=falhou").json()
    assert len(remaining) == 1
    assert remaining[0]["competence"] == "2026-10"

    # Empty state: filtering for a competence with no failures returns 0 processed
    empty = client_api.post("/api/logs/retry-failed", json={"competence": "2026-12"}).json()
    assert empty["processed"] == 0
    assert empty["sent"] == 0


def test_scheduler_auto_retry_stops_at_max_retries():
    db = open_database(":memory:")
    wa = ToggleableWhatsappProvider(should_fail=True)
    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    db.execute(
        """
        INSERT INTO dispatch_logs (client_id, category, competence, rendered_message, channel, status, error_message, sent_at, retry_count)
        VALUES (?, 'aviso', '2026-11', 'Teste', 'evolution_api', 'falhou', 'Offline', '2026-11-27T10:00:00Z', 2)
        """,
        (c1["id"],),
    )
    db.commit()

    # 3rd attempt (retry_count 2 -> 3) still fails
    r1 = asyncio.run(process_failed_retries(db, wa, max_retries=3))
    assert r1 == {"processed": 1, "sent": 0, "failed": 1}

    # Next scheduler cycle must skip because retry_count == 3
    wa.should_fail = False
    r2 = asyncio.run(process_failed_retries(db, wa, max_retries=3))
    assert r2 == {"processed": 0, "sent": 0, "failed": 0}
