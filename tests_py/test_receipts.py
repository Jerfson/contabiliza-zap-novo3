"""Tests for 011-recebimento-por-competencia (receipt tracking & rule skipping)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.clients import create_client


def _setup_app():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client_api = TestClient(create_app(db=db))
    client_api.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    return db, client_api


def test_receipts_mark_list_filter_and_unmark():
    db, client_api = _setup_app()
    c1 = create_client(db, {"name": "Ana", "company": "Alpha", "whatsapp": "11999990001", "tags": ["maquininha"]})
    c2 = create_client(db, {"name": "Bruno", "company": "Beta", "whatsapp": "11999990002", "tags": ["imposto"]})

    # Initially both are pending for 2026-11
    res1 = client_api.get("/api/receipts?competence=2026-11")
    assert res1.status_code == 200
    body1 = res1.json()
    assert body1["summary"] == {"total": 2, "received": 0, "in_review": 0, "pending": 2}

    # Mark Ana as received in 2026-11
    put_res = client_api.put(
        f"/api/receipts/{c1['id']}",
        json={"competence": "2026-11", "notes": "Extrato enviado por e-mail"},
    )
    assert put_res.status_code == 200
    assert put_res.json()["status"] == "received"

    # Check summary and filters in 2026-11
    only_received = client_api.get("/api/receipts?competence=2026-11&status=received").json()
    assert only_received["summary"] == {"total": 2, "received": 1, "in_review": 0, "pending": 1}
    assert len(only_received["items"]) == 1
    assert only_received["items"][0]["client_id"] == c1["id"]
    assert only_received["items"][0]["notes"] == "Extrato enviado por e-mail"

    # Other competence (2026-12) must remain pending for both
    dec = client_api.get("/api/receipts?competence=2026-12").json()
    assert dec["summary"] == {"total": 2, "received": 0, "in_review": 0, "pending": 2}

    # Unmark Ana in 2026-11
    del_res = client_api.delete(f"/api/receipts/{c1['id']}?competence=2026-11")
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "pending"

    after_del = client_api.get("/api/receipts?competence=2026-11").json()
    assert after_del["summary"] == {"total": 2, "received": 0, "in_review": 0, "pending": 2}
    assert {item["client_id"] for item in after_del["items"]} == {c1["id"], c2["id"]}


def test_receipts_skip_automatic_rules_but_allow_adhoc():
    db, client_api = _setup_app()
    c1 = create_client(db, {"name": "Ana", "whatsapp": "11999990001"})
    c2 = create_client(db, {"name": "Bruno", "whatsapp": "11999990002"})

    tpl = client_api.get("/api/templates").json()[0]
    client_api.post(
        "/api/rules",
        json={"name": "Regra Maquininha", "template_id": tpl["id"], "day_of_month": 5},
    )

    # Mark Ana as received for 2026-11
    client_api.put(f"/api/receipts/{c1['id']}", json={"competence": "2026-11"})

    # Run automatic rules for day 5 in 2026-11 -> Ana skipped, Bruno sent
    run = client_api.post("/api/dispatch/run-rules", json={"day_of_month": 5, "competence": "2026-11"}).json()
    assert run["sent"] == 1
    assert run["skipped"] == 1
    assert [log["client_id"] for log in run["logs"]] == [c2["id"]]

    # Ad-hoc dispatch still sends to Ana normally
    adhoc = client_api.post(
        "/api/dispatch/adhoc",
        json={"custom_body": "Aviso geral", "category": "aviso", "client_ids": [c1["id"]]},
    ).json()
    assert adhoc["sent"] == 1


def test_receipts_validation_errors():
    _db, client_api = _setup_app()
    assert client_api.get("/api/receipts?competence=11/2026").status_code == 400
    assert client_api.put("/api/receipts/99999", json={"competence": "2026-11"}).status_code == 404
    assert client_api.put("/api/receipts/1", json={"competence": "invalid"}).status_code == 400
    assert client_api.delete("/api/receipts/99999?competence=2026-11").status_code == 404
