"""Parity tests for clients, templates, rules, dispatch idempotency, logs, and static files."""

from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient

from app.core.db import open_database
from app.core.errors import AppError
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.clients import normalize_whatsapp
from app.services.dispatcher import process_rules_for_date
from app.services.templates import render_template


def _authed_client():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))
    res = client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})
    assert res.status_code == 201
    return client, db


def test_normalize_whatsapp_and_render_template():
    assert normalize_whatsapp("(11) 99999-0001") == "5511999990001"
    assert normalize_whatsapp("5511988887777") == "5511988887777"
    assert normalize_whatsapp("098984714199") == "5598984714199"

    with pytest.raises(AppError):
        normalize_whatsapp("989984714199")

    with pytest.raises(AppError):
        normalize_whatsapp("55989984714199")

    rendered = render_template(
        "Olá {{nome}} da {{empresa}} ({{desconhecida}})",
        {"nome": "João", "empresa": "Padaria Central"},
    )
    assert rendered["text"] == "Olá João da Padaria Central ({{desconhecida}})"
    assert rendered["unknownVars"] == ["desconhecida"]


def test_clients_templates_rules_and_idempotency():
    client, db = _authed_client()

    tpls = client.get("/api/templates").json()
    assert len(tpls) == 4
    tpl_id = tpls[0]["id"]

    c_res = client.post(
        "/api/clients",
        json={
            "name": "Maria",
            "company": "Loja Sol",
            "whatsapp": "11999991111",
            "email": "maria@sol.com",
            "tags": ["maquininha", "vip"],
        },
    )
    assert c_res.status_code == 201
    c_id = c_res.json()["id"]
    assert c_res.json()["whatsapp"] == "5511999991111"

    dup = client.post("/api/clients", json={"name": "Outro", "whatsapp": "(11) 99999-1111"})
    assert dup.status_code == 409

    r_res = client.post(
        "/api/rules",
        json={
            "name": "Regra Maquininha",
            "template_id": tpl_id,
            "day_of_month": 10,
            "target_tag": "maquininha",
        },
    )
    assert r_res.status_code == 201
    rule_id = r_res.json()["id"]

    assert client.delete(f"/api/templates/{tpl_id}").status_code == 409

    run1 = client.post("/api/dispatch/run-rules", json={"day_of_month": 10, "competence": "2026-11"}).json()
    assert run1["sent"] == 1
    assert run1["skipped"] == 0

    run2 = asyncio.run(process_rules_for_date(db, options={"dayOfMonth": 10, "competence": "2026-11"}))
    assert run2["sent"] == 0
    assert run2["skipped"] == 1

    adhoc = client.post(
        "/api/dispatch/adhoc",
        json={"client_ids": [c_id], "custom_body": "Oi {{nome}}!", "category": "aviso"},
    )
    assert adhoc.status_code == 200
    assert adhoc.json()["sent"] == 1

    dash = client.get("/api/dashboard").json()
    assert dash["activeClients"] == 1
    assert dash["activeRules"] == 1

    logs = client.get("/api/logs?category=aviso").json()
    assert len(logs) == 2

    del_c = client.delete(f"/api/clients/{c_id}").json()
    assert del_c["action"] == "deactivated"
    assert del_c["client"]["active"] is False

    toggled = client.patch(f"/api/rules/{rule_id}/toggle", json={}).json()
    assert toggled["active"] is False
    assert client.delete(f"/api/rules/{rule_id}").status_code == 200

    assert client.get("/").status_code == 200
