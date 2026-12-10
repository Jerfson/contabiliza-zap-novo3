"""Tests for ad-hoc batch queue and cancellation."""

from __future__ import annotations

import asyncio
import time

import httpx

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.provider import LocalWhatsappProvider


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
