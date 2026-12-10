"""Parity tests for CSV import (02-clients-csv-cert.feature)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.db import open_database
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests


def test_csv_import_preview_and_commit():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))
    client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    client.post("/api/clients", json={"name": "Existente", "whatsapp": "11999990001"})

    tpl_res = client.get("/api/clients/import/template")
    assert tpl_res.status_code == 200
    assert "nome,empresa,whatsapp,email,tags" in tpl_res.text

    csv_text = "\n".join(
        [
            "nome;empresa;whatsapp;email;tags",
            "João Silva;Mercado;11999990001;j@m.com;simples",
            "Maria Nova;Padaria;11988880002;m@p.com;imposto",
            "Sem Fone;Empresa;;x@x.com;aviso",
            "Maria Duplicada;Outra;11988880002;m2@p.com;aviso",
        ]
    )

    prev = client.post("/api/clients/import/preview", json={"csvText": csv_text})
    assert prev.status_code == 200
    assert prev.json()["summary"] == {"total": 4, "valid": 1, "duplicate": 2, "invalid": 1}

    commit = client.post("/api/clients/import/commit", json={"csvText": csv_text})
    assert commit.status_code == 200
    assert commit.json()["imported"] == 1
    assert commit.json()["skipped"] == 3


def test_csv_import_with_cnpj_and_cert_valid_until():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))
    client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    csv_text = "\n".join(
        [
            "nome,empresa,whatsapp,email,cnpj,validade_certificado",
            "Empresa Com Zap,Empresa Com Zap,11977776666,a@b.com,12345678000190,31/12/2027",
            "Empresa Sem Zap,Empresa Sem Zap,,c@d.com,98765432000110,2028-06-15",
            "Data Invalida,Data Invalida,11966665555,e@f.com,11222333000144,99/99/9999",
        ]
    )

    prev = client.post("/api/clients/import/preview", json={"csvText": csv_text})
    assert prev.status_code == 200
    assert prev.json()["summary"] == {"total": 3, "valid": 2, "duplicate": 0, "invalid": 1}

    commit = client.post("/api/clients/import/commit", json={"csvText": csv_text})
    assert commit.status_code == 200
    assert commit.json()["imported"] == 2

    rows = client.get("/api/clients").json()
    by_name = {r["name"]: r for r in rows}
    assert by_name["Empresa Com Zap"]["document"] == "12.345.678/0001-90"
    assert by_name["Empresa Com Zap"]["cert_valid_until"] == "2027-12-31"
    assert by_name["Empresa Com Zap"]["whatsapp"] == "5511977776666"
    assert by_name["Empresa Sem Zap"]["document"] == "98.765.432/0001-10"
    assert by_name["Empresa Sem Zap"]["cert_valid_until"] == "2028-06-15"
    assert by_name["Empresa Sem Zap"]["whatsapp"] == ""
