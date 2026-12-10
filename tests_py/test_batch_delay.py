"""Tests for 018-cadencia-lote-20-60s-pausa-5m (20-60s per message + 300s pause every 20 sends)."""

from __future__ import annotations

import asyncio

from app.core.db import open_database
from app.services.clients import create_client
from app.services.dispatcher import AdHocJobManager, apply_evolution_batch_delay, process_rules_for_date, send_adhoc
from app.services.provider import EvolutionWhatsappProvider, LocalWhatsappProvider
from app.services.rules import create_rule


def test_apply_evolution_batch_delay_rules_and_block_pause(monkeypatch):
    slept: list[float] = []
    ticks: list[int] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    evo = EvolutionWhatsappProvider(base_url="http://localhost:8080", instance="inst", api_key="key")
    local = LocalWhatsappProvider()

    assert asyncio.run(apply_evolution_batch_delay(evo, 0)) == 0.0
    assert asyncio.run(apply_evolution_batch_delay(local, 1)) == 0.0
    assert slept == []

    delay = asyncio.run(apply_evolution_batch_delay(evo, 1, on_tick=ticks.append))
    assert 20.0 <= delay <= 60.0
    assert len(slept) == int(delay)
    assert all(s == 1.0 for s in slept)
    assert ticks[0] == int(delay)
    assert ticks[-1] == 0

    slept.clear()
    ticks.clear()
    pause_delay = asyncio.run(apply_evolution_batch_delay(evo, 20, on_tick=ticks.append))
    assert pause_delay == 300.0
    assert len(slept) == 300
    assert ticks[0] == 300
    assert ticks[-1] == 0

    slept.clear()
    next_delay = asyncio.run(apply_evolution_batch_delay(evo, 21))
    assert 20.0 <= next_delay <= 60.0
    assert len(slept) == int(next_delay)


def test_batch_delay_applied_in_rules_and_adhoc_for_evolution(monkeypatch):
    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    async def fake_send(self, *, client, message, category=""):
        return {"ok": True, "channel": self.channel, "link": "https://wa.me/123"}

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(EvolutionWhatsappProvider, "send", fake_send)

    db = open_database(":memory:")
    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    c2 = create_client(db, {"name": "Bruno", "whatsapp": "11999990002"})
    c3 = create_client(db, {"name": "Carla", "whatsapp": "11999990003"})

    tpl_id = db.execute("SELECT id FROM templates LIMIT 1").fetchone()["id"]
    create_rule(db, {"name": "Regra Lote", "template_id": tpl_id, "day_of_month": 4, "send_time": "09:00"})

    evo = EvolutionWhatsappProvider(base_url="http://localhost:8080", instance="inst", api_key="key")

    res_rules = asyncio.run(
        process_rules_for_date(
            db,
            provider=evo,
            options={"dayOfMonth": 4, "competence": "2026-12", "respectTime": True, "currentTime": "09:00"},
        )
    )
    assert res_rules["sent"] == 3
    assert 40 <= len(slept) <= 120

    slept.clear()
    res_adhoc = asyncio.run(
        send_adhoc(
            db,
            provider=evo,
            payload={"custom_body": "Olá {{nome}}", "client_ids": [c1["id"], c2["id"], c3["id"]]},
        )
    )
    assert res_adhoc["sent"] == 3
    assert 40 <= len(slept) <= 120


def test_batch_delay_applied_in_cert_alerts_and_retries_for_evolution(monkeypatch):
    from datetime import date, timedelta

    from app.services.cert_alerts import process_certificate_alerts, send_certificate_renewal_reminder
    from app.services.dispatcher import process_failed_retries, retry_failed_logs

    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    async def fake_send(self, *, client, message, category=""):
        return {"ok": True, "channel": self.channel, "link": "https://wa.me/123"}

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(EvolutionWhatsappProvider, "send", fake_send)

    db = open_database(":memory:")
    exp_date = (date.today() + timedelta(days=15)).isoformat()
    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001", "cert_valid_until": exp_date})
    c2 = create_client(db, {"name": "Bruno", "whatsapp": "11999990002", "cert_valid_until": exp_date})

    evo = EvolutionWhatsappProvider(base_url="http://localhost:8080", instance="inst", api_key="key")

    res_manual_cert = asyncio.run(
        send_certificate_renewal_reminder(db, provider=evo, client_ids=[c1["id"], c2["id"]], days=30)
    )
    assert res_manual_cert["sent"] == 2
    assert 20 <= len(slept) <= 60

    slept.clear()
    res_auto_cert = asyncio.run(process_certificate_alerts(db, provider=evo, force=True))
    assert res_auto_cert["sent"] == 2
    assert 20 <= len(slept) <= 60

    for client in (c1, c2):
        db.execute(
            """
            INSERT INTO dispatch_logs (client_id, category, competence, rendered_message, channel, status, error_message, sent_at, retry_count)
            VALUES (?, 'aviso', '2026-12', 'Msg', 'evolution_api', 'falhou', 'err', '2026-12-09T10:00:00Z', 0)
            """,
            (client["id"],),
        )
    db.commit()

    slept.clear()
    res_retry = asyncio.run(retry_failed_logs(db, provider=evo))
    assert res_retry["sent"] == 2
    assert 20 <= len(slept) <= 60

    for client in (c1, c2):
        db.execute(
            """
            INSERT INTO dispatch_logs (client_id, category, competence, rendered_message, channel, status, error_message, sent_at, retry_count)
            VALUES (?, 'aviso', '2026-12', 'Msg', 'evolution_api', 'falhou', 'err', '2026-12-09T10:00:00Z', 0)
            """,
            (client["id"],),
        )
    db.commit()

    slept.clear()
    res_auto_retry = asyncio.run(process_failed_retries(db, provider=evo))
    assert res_auto_retry["sent"] == 2
    assert 20 <= len(slept) <= 60


def test_adhoc_job_manager_countdown_and_cancel(monkeypatch):
    async def fake_send(self, *, client, message, category=""):
        return {"ok": True, "channel": self.channel, "link": "https://wa.me/123"}

    monkeypatch.setattr(EvolutionWhatsappProvider, "send", fake_send)
    monkeypatch.setattr("app.services.dispatcher.random.randint", lambda a, b: 25)

    async def _run():
        db = open_database(":memory:")
        c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
        c2 = create_client(db, {"name": "Bruno", "whatsapp": "11999990002"})
        evo = EvolutionWhatsappProvider(base_url="http://localhost:8080", instance="inst", api_key="key")

        mgr = AdHocJobManager()
        st = mgr.start(db, evo, {"custom_body": "Olá {{nome}}", "client_ids": [c1["id"], c2["id"]]})
        assert st["delay_remaining_seconds"] == 0

        # Wait briefly until the first send finishes and the countdown starts
        for _ in range(30):
            cur = mgr.get_status()
            if cur["phase"] == "waiting_next_message" and cur["delay_remaining_seconds"] > 0:
                break
            await asyncio.sleep(0.05)

        cur = mgr.get_status()
        assert cur["phase"] == "waiting_next_message"
        assert 1 <= cur["delay_remaining_seconds"] <= 25

        mgr.cancel()
        for _ in range(30):
            done_st = mgr.get_status()
            if done_st["status"] == "cancelled":
                break
            await asyncio.sleep(0.05)

        assert done_st["status"] == "cancelled"
        assert done_st["sent"] == 1
        assert done_st["delay_remaining_seconds"] == 0

    asyncio.run(_run())
