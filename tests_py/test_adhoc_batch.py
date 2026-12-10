"""Tests for ad-hoc batch queue, block pause, cancellation, and settings validation."""

from __future__ import annotations

import asyncio
import time

import httpx
from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.dispatcher import apply_evolution_batch_delay
from app.services.provider import EvolutionWhatsappProvider, LocalWhatsappProvider


def _make_authed_client(provider=None):
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    app = create_app(db=db, provider=provider or LocalWhatsappProvider())
    client = TestClient(app)
    res = client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    assert res.status_code == 201
    return client, db


def test_settings_adhoc_batch_defaults_and_validation():
    client, _db = _make_authed_client()

    get_res = client.get("/api/settings")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["adhoc_batch_size"] == 20
    assert data["adhoc_block_pause_min_seconds"] == 120
    assert data["adhoc_block_pause_max_seconds"] == 180

    upd = client.put(
        "/api/settings",
        json={
            "adhoc_batch_size": 15,
            "adhoc_block_pause_min_seconds": 60,
            "adhoc_block_pause_max_seconds": 90,
        },
    )
    assert upd.status_code == 200
    assert upd.json()["adhoc_batch_size"] == 15
    assert upd.json()["adhoc_block_pause_min_seconds"] == 60
    assert upd.json()["adhoc_block_pause_max_seconds"] == 90

    bad_range = client.put(
        "/api/settings",
        json={
            "adhoc_batch_size": 20,
            "adhoc_block_pause_min_seconds": 200,
            "adhoc_block_pause_max_seconds": 100,
        },
    )
    assert bad_range.status_code == 400


def test_apply_evolution_batch_delay_block_pause(monkeypatch):
    sleeps: list[float] = []

    async def fake_sleep(delay: float):
        sleeps.append(delay)

    monkeypatch.setattr("app.services.dispatcher.asyncio.sleep", fake_sleep)
    monkeypatch.setattr("app.services.dispatcher.random.uniform", lambda a, b: (a + b) / 2)

    evo = EvolutionWhatsappProvider(base_url="http://127.0.0.1:8080", instance="inst", api_key="key")

    d0 = asyncio.run(apply_evolution_batch_delay(evo, 0, block_size=2, block_pause_min=120, block_pause_max=180))
    d1 = asyncio.run(apply_evolution_batch_delay(evo, 1, block_size=2, block_pause_min=120, block_pause_max=180))
    d2 = asyncio.run(apply_evolution_batch_delay(evo, 2, block_size=2, block_pause_min=120, block_pause_max=180))

    assert d0 == 0.0
    assert d1 == 11.5
    assert d2 == 150.0
    assert sleeps == [11.5, 150.0]


def test_adhoc_start_status_and_409_conflict():
    class SlowProvider:
        channel = "whatsapp_local"

        async def send(self, *, client, message, category=""):
            await asyncio.sleep(0.05)
            return {"ok": True, "channel": self.channel, "link": "https://wa.me/5511999990001"}

    async def _run():
        clear_rate_limit_for_tests()
        db = open_database(":memory:")
        app = create_app(db=db, provider=SlowProvider())
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            setup = await client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
            assert setup.status_code == 201

            for i in range(3):
                res = await client.post(
                    "/api/clients",
                    json={"name": f"Cliente {i}", "whatsapp": f"1199999000{i}", "tags": ["lote"]},
                )
                assert res.status_code == 201

            idle = await client.get("/api/dispatch/adhoc/status")
            assert idle.status_code == 200
            assert idle.json()["status"] == "idle"

            start = await client.post(
                "/api/dispatch/adhoc/start",
                json={"custom_body": "Olá {{nome}}", "category": "aviso", "tag": "lote"},
            )
            assert start.status_code == 200
            assert start.json()["status"] == "running"
            assert start.json()["total"] == 3

            conflict = await client.post(
                "/api/dispatch/adhoc/start",
                json={"custom_body": "Outro", "category": "aviso", "tag": "lote"},
            )
            assert conflict.status_code == 409

            deadline = time.monotonic() + 3.0
            status_data = {}
            while time.monotonic() < deadline:
                status_data = (await client.get("/api/dispatch/adhoc/status")).json()
                if status_data["status"] == "completed":
                    break
                await asyncio.sleep(0.03)

            assert status_data["status"] == "completed"
            assert status_data["processed"] == 3
            assert status_data["sent"] == 3
            assert status_data["failed"] == 0
            assert len(status_data["logs"]) == 3

    asyncio.run(_run())


def test_adhoc_cancel_stops_remaining_clients():
    class SlowProvider:
        channel = "whatsapp_local"

        async def send(self, *, client, message, category=""):
            await asyncio.sleep(0.08)
            return {"ok": True, "channel": self.channel, "link": "https://wa.me/5511999990001"}

    async def _run():
        clear_rate_limit_for_tests()
        db = open_database(":memory:")
        app = create_app(db=db, provider=SlowProvider())
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            setup = await client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
            assert setup.status_code == 201

            for i in range(5):
                await client.post(
                    "/api/clients",
                    json={"name": f"Cliente {i}", "whatsapp": f"1198888000{i}", "tags": ["cancel"]},
                )

            start = await client.post(
                "/api/dispatch/adhoc/start",
                json={"custom_body": "Olá {{nome}}", "category": "aviso", "tag": "cancel"},
            )
            assert start.status_code == 200

            cancel = await client.post("/api/dispatch/adhoc/cancel")
            assert cancel.status_code == 200
            assert cancel.json()["cancel_requested"] is True

            deadline = time.monotonic() + 3.0
            status_data = {}
            while time.monotonic() < deadline:
                status_data = (await client.get("/api/dispatch/adhoc/status")).json()
                if status_data["status"] in ("cancelled", "completed"):
                    break
                await asyncio.sleep(0.03)

            assert status_data["status"] == "cancelled"
            assert status_data["processed"] < 5

    asyncio.run(_run())
