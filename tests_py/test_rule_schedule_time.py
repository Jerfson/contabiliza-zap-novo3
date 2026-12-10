"""Tests for 014-horario-regras-automacoes (send_time validation and scheduler filtering)."""

from __future__ import annotations

import asyncio

from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.clients import create_client
from app.services.dispatcher import process_rules_for_date


def _setup_app():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client_api = TestClient(create_app(db=db))
    client_api.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    return db, client_api


def test_rule_send_time_create_default_and_validation():
    _db, client_api = _setup_app()
    tpl = client_api.get("/api/templates").json()[0]

    # Default send_time when omitted -> "00:00"
    res_default = client_api.post(
        "/api/rules",
        json={"name": "Regra Padrão", "template_id": tpl["id"], "day_of_month": 5},
    )
    assert res_default.status_code == 201
    assert res_default.json()["send_time"] == "00:00"

    # Explicit valid send_time
    res_time = client_api.post(
        "/api/rules",
        json={"name": "Regra 18:08", "template_id": tpl["id"], "day_of_month": 5, "send_time": "18:08"},
    )
    assert res_time.status_code == 201
    assert res_time.json()["send_time"] == "18:08"

    # Invalid send_time -> 400
    res_bad = client_api.post(
        "/api/rules",
        json={"name": "Regra Inválida", "template_id": tpl["id"], "day_of_month": 5, "send_time": "25:99"},
    )
    assert res_bad.status_code == 400

    listed = client_api.get("/api/rules").json()
    assert [r["send_time"] for r in listed] == ["00:00", "18:08"]


def test_scheduler_respects_send_time_and_manual_bypasses_it():
    db, client_api = _setup_app()
    create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    tpl = client_api.get("/api/templates").json()[0]

    client_api.post(
        "/api/rules",
        json={"name": "Regra Tarde", "template_id": tpl["id"], "day_of_month": 27, "send_time": "18:08"},
    )

    # Before 18:08 with respectTime=True -> does not send
    early = asyncio.run(
        process_rules_for_date(
            db,
            options={"dayOfMonth": 27, "competence": "2026-11", "respectTime": True, "currentTime": "18:05"},
        )
    )
    assert early["rulesMatched"] == 0
    assert early["sent"] == 0

    # At 18:08 with respectTime=True -> sends once
    on_time = asyncio.run(
        process_rules_for_date(
            db,
            options={"dayOfMonth": 27, "competence": "2026-11", "respectTime": True, "currentTime": "18:08"},
        )
    )
    assert on_time["rulesMatched"] == 1
    assert on_time["sent"] == 1

    # Subsequent tick at 18:09 -> idempotency skips
    later = asyncio.run(
        process_rules_for_date(
            db,
            options={"dayOfMonth": 27, "competence": "2026-11", "respectTime": True, "currentTime": "18:09"},
        )
    )
    assert later["sent"] == 0
    assert later["skipped"] == 1

    # Manual run-rules also respects send_time by default for a future rule
    client_api.post(
        "/api/rules",
        json={"name": "Regra Noite", "template_id": tpl["id"], "day_of_month": 27, "send_time": "23:59"},
    )
    manual_respecting = client_api.post(
        "/api/dispatch/run-rules",
        json={"day_of_month": 27, "competence": "2026-11"},
    ).json()
    assert manual_respecting["sent"] == 0

    # Explicit respect_time=False can still force immediate execution
    manual_forced = client_api.post(
        "/api/dispatch/run-rules",
        json={"day_of_month": 27, "competence": "2026-11", "respect_time": False},
    ).json()
    assert manual_forced["sent"] == 1


def test_update_rule_endpoint():
    _db, client_api = _setup_app()
    templates = client_api.get("/api/templates").json()
    tpl1, tpl2 = templates[0], templates[1]

    created = client_api.post(
        "/api/rules",
        json={
            "name": "Regra Original",
            "template_id": tpl1["id"],
            "day_of_month": 5,
            "send_time": "09:00",
            "target_tag": "maquininha",
        },
    ).json()

    # Pause rule first to ensure update preserves active flag
    client_api.patch(f"/api/rules/{created['id']}/toggle", json={"active": False})

    updated_res = client_api.put(
        f"/api/rules/{created['id']}",
        json={
            "name": "Regra Editada",
            "template_id": tpl2["id"],
            "day_of_month": 15,
            "send_time": "14:30",
            "target_tag": "VIP",
        },
    )
    assert updated_res.status_code == 200
    updated = updated_res.json()
    assert updated["id"] == created["id"]
    assert updated["name"] == "Regra Editada"
    assert updated["template_id"] == tpl2["id"]
    assert updated["template_title"] == tpl2["title"]
    assert updated["day_of_month"] == 15
    assert updated["send_time"] == "14:30"
    assert updated["target_tag"] == "vip"
    assert updated["active"] is False

    # Invalid day -> 400
    bad_res = client_api.put(
        f"/api/rules/{created['id']}",
        json={"name": "Regra Editada", "template_id": tpl2["id"], "day_of_month": 31, "send_time": "14:30"},
    )
    assert bad_res.status_code == 400

    # Nonexistent rule -> 404
    missing_res = client_api.put(
        "/api/rules/9999",
        json={"name": "Inexistente", "template_id": tpl2["id"], "day_of_month": 10, "send_time": "10:00"},
    )
    assert missing_res.status_code == 404
