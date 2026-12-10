"""Parity tests for A1 certificate parsing and milestone alerts."""

from __future__ import annotations

import asyncio
import base64
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID
from fastapi.testclient import TestClient

from app.core.db import open_database
from app.core.errors import AppError
from app.main import create_app
from app.services.auth import clear_rate_limit_for_tests
from app.services.cert_alerts import get_expiring_certificates, process_certificate_alerts
from app.services.certificate import parse_a1_certificate
from app.services.clients import create_client
from app.services.settings import update_settings


def _build_test_pfx(cn: str, org: str, email: str, password: str, valid_days: int = 20) -> str:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = datetime.now(timezone.utc)
    subject = x509.Name(
        [
            x509.NameAttribute(NameOID.COMMON_NAME, cn),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, org),
            x509.NameAttribute(NameOID.EMAIL_ADDRESS, email),
        ]
    )
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=valid_days))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    pfx_bytes = pkcs12.serialize_key_and_certificates(
        name=b"test",
        key=key,
        cert=cert,
        cas=None,
        encryption_algorithm=serialization.BestAvailableEncryption(password.encode("utf-8")),
    )
    return base64.b64encode(pfx_bytes).decode("ascii")


def test_parse_a1_certificate_and_alerts():
    b64 = _build_test_pfx(
        cn="EMPRESA EXEMPLO LTDA:12345678000199",
        org="EMPRESA EXEMPLO LTDA",
        email="contato@exemplo.com.br",
        password="segredo",
        valid_days=15,
    )
    parsed = parse_a1_certificate(b64, "segredo")
    assert parsed["name"] == "EMPRESA EXEMPLO LTDA"
    assert parsed["document"] == "12.345.678/0001-99"
    assert parsed["documentType"] == "CNPJ"
    assert parsed["email"] == "contato@exemplo.com.br"
    assert parsed["expired"] is False

    try:
        parse_a1_certificate(b64, "errada")
        assert False, "Expected AppError"
    except AppError as err:
        assert err.status_code == 400


def test_certificate_auto_alerts_idempotency():
    clear_rate_limit_for_tests()
    db = open_database(":memory:")
    client = TestClient(create_app(db=db))
    client.post("/api/auth/setup", json={"username": "admin", "password": "password123"})

    ref = datetime(2026, 11, 1, tzinfo=timezone.utc)
    create_client(
        db,
        {
            "name": "Cliente 15d",
            "whatsapp": "11999992222",
            "cert_valid_until": "2026-11-16",
        },
    )
    create_client(
        db,
        {
            "name": "Cliente Vencido",
            "whatsapp": "11999993333",
            "cert_valid_until": "2026-10-20",
        },
    )

    expiring = get_expiring_certificates(db, days=30, reference_date=ref)
    assert len(expiring) == 2
    assert expiring[0]["urgency"] == "vencido"
    assert expiring[1]["urgency"] == "atencao"

    res_disabled = asyncio.run(process_certificate_alerts(db, reference_date=ref))
    assert res_disabled["skippedDisabled"] is True

    update_settings(db, {"cert_auto_enabled": True, "cert_auto_milestones": [30, 15, 7, 0]})
    res1 = asyncio.run(process_certificate_alerts(db, reference_date=ref))
    assert res1["sent"] == 2
    assert res1["skipped"] == 0

    res2 = asyncio.run(process_certificate_alerts(db, reference_date=ref))
    assert res2["sent"] == 0
    assert res2["skipped"] == 2


def test_scheduler_loop_calls_certificate_alerts_without_type_error(monkeypatch):
    from app import main as app_main

    db = open_database(":memory:")
    sleep_calls = 0
    logged_errors: list[str] = []

    async def fake_sleep(_seconds: float) -> None:
        nonlocal sleep_calls
        sleep_calls += 1
        if sleep_calls > 1:
            raise asyncio.CancelledError

    monkeypatch.setattr(app_main.asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(app_main.logger, "exception", lambda msg, *a, **kw: logged_errors.append(msg))

    try:
        asyncio.run(app_main._scheduler_loop(db))
    except asyncio.CancelledError:
        pass

    assert logged_errors == []


def test_optional_whatsapp_only_for_certificate_and_migration(tmp_path) -> None:
    import sqlite3

    db_path = tmp_path / "legacy_clients.sqlite"
    legacy = sqlite3.connect(db_path)
    legacy.executescript(
        """
        CREATE TABLE clients (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          company TEXT NOT NULL DEFAULT '',
          whatsapp TEXT NOT NULL UNIQUE,
          email TEXT NOT NULL DEFAULT '',
          document TEXT NOT NULL DEFAULT '',
          cert_valid_until TEXT NOT NULL DEFAULT '',
          tags TEXT NOT NULL DEFAULT '[]',
          active INTEGER NOT NULL DEFAULT 1,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );
        INSERT INTO clients (name, company, whatsapp, email, document, cert_valid_until, tags, active, created_at, updated_at)
        VALUES ('Existente', 'Emp', '5511999990000', '', '', '', '[]', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z');
        """
    )
    legacy.commit()
    legacy.close()

    db = open_database(db_path)
    try:
        # Normal creation without whatsapp still fails
        try:
            create_client(db, {"name": "Sem WhatsApp Normal", "whatsapp": ""})
            raise AssertionError("Era esperado AppError para cliente normal sem WhatsApp")
        except AppError as exc:
            assert exc.status_code == 400

        # Invalid non-empty whatsapp fails even with allow_empty_whatsapp=True
        try:
            create_client(
                db,
                {
                    "name": "Cert Invalido",
                    "whatsapp": "123",
                    "cert_valid_until": "2027-01-01",
                    "allow_empty_whatsapp": True,
                },
            )
            raise AssertionError("Era esperado AppError para WhatsApp parcial inválido")
        except AppError as exc:
            assert exc.status_code == 400

        # Multiple clients via certificate without whatsapp succeed without UNIQUE conflict
        c1 = create_client(
            db,
            {
                "name": "Certificado Um",
                "company": "Empresa Um",
                "whatsapp": "",
                "cert_valid_until": "2027-05-01",
                "tags": ["certificado-a1"],
                "allow_empty_whatsapp": True,
            },
        )
        c2 = create_client(
            db,
            {
                "name": "Certificado Dois",
                "company": "Empresa Dois",
                "whatsapp": "",
                "cert_valid_until": "2027-06-01",
                "tags": ["certificado-a1"],
                "allow_empty_whatsapp": True,
            },
        )
        assert c1["whatsapp"] == ""
        assert c2["whatsapp"] == ""

        # Providers handle empty whatsapp gracefully
        from app.services.provider import EvolutionWhatsappProvider, LocalWhatsappProvider

        local_res = asyncio.run(LocalWhatsappProvider().send(client=c1, message="Oi"))
        assert local_res["ok"] is False
        assert "sem WhatsApp" in local_res["error"]

        evo = EvolutionWhatsappProvider(base_url="http://127.0.0.1:8080", instance="test", api_key="k")
        evo_res = asyncio.run(evo.send(client=c1, message="Oi"))
        assert evo_res["ok"] is False
        assert "sem WhatsApp" in evo_res["error"]
    finally:
        db.close()


def test_batch_certificate_folder_preview_and_commit(tmp_path) -> None:
    clear_rate_limit_for_tests()
    cert_dir = tmp_path / "certs"
    sub_dir = cert_dir / "filial"
    sub_dir.mkdir(parents=True)

    pfx_existing_b64 = _build_test_pfx("EMPRESA EXISTENTE:12345678000190", "Empresa Existente LTDA", "fin@existente.com", "senhaA", valid_days=90)
    pfx_new_b64 = _build_test_pfx("EMPRESA NOVA:98765432000110", "Empresa Nova LTDA", "contato@nova.com", "senhaB", valid_days=120)
    pfx_wrong_pwd_b64 = _build_test_pfx("OUTRA:11122233000144", "Outra LTDA", "", "outra_senha", valid_days=60)

    (cert_dir / "existente.pfx").write_bytes(base64.b64decode(pfx_existing_b64))
    (sub_dir / "nova.p12").write_bytes(base64.b64decode(pfx_new_b64))
    (cert_dir / "bloqueado.pfx").write_bytes(base64.b64decode(pfx_wrong_pwd_b64))

    db = open_database(tmp_path / "batch_test.sqlite")
    try:
        existing = create_client(
            db,
            {
                "name": "Contato Existente",
                "company": "Empresa Existente LTDA",
                "whatsapp": "11999998888",
                "document": "12.345.678/0001-90",
                "cert_valid_until": "2025-01-01",
                "tags": ["vip"],
            },
        )

        app = create_app(db=db)
        with TestClient(app) as client:
            assert client.post("/api/auth/setup", json={"username": "admin", "password": "Admin123!"}).status_code == 201
            prev_res = client.post(
                "/api/clients/certificates/batch-preview",
                json={
                    "folderPath": str(cert_dir),
                    "recursive": True,
                    "passwords": ["senhaA", "senhaB"],
                },
            )
            assert prev_res.status_code == 200
            prev = prev_res.json()
            assert prev["summary"] == {"create": 1, "update": 1, "skipped": 0, "error": 1, "total": 3}

            by_file = {r["filename"]: r for r in prev["rows"]}
            assert by_file["existente.pfx"]["action"] == "update"
            assert by_file["existente.pfx"]["existing_client_id"] == existing["id"]
            assert by_file["filial\\nova.p12"]["action"] == "create" or by_file.get("filial/nova.p12", {}).get("action") == "create"
            assert by_file["bloqueado.pfx"]["action"] == "error"

            commit_res = client.post(
                "/api/clients/certificates/batch-commit",
                json={"rows": prev["rows"]},
            )
            assert commit_res.status_code == 200
            committed = commit_res.json()
            assert committed["created"] == 1
            assert committed["updated"] == 1
            assert committed["skipped"] == 1
            assert committed["errors"] == []

            clients = client.get("/api/clients").json()
            assert len(clients) == 2
            updated_existing = next(c for c in clients if c["id"] == existing["id"])
            assert updated_existing["whatsapp"] == "5511999998888"
            assert updated_existing["cert_valid_until"] != "2025-01-01"
            assert "vip" in updated_existing["tags"]
            assert "certificado-a1" in updated_existing["tags"]

            created_new = next(c for c in clients if c["id"] != existing["id"])
            assert created_new["whatsapp"] == ""
            assert created_new["document"] == "98.765.432/0001-10"
            assert "certificado-a1" in created_new["tags"]
    finally:
        db.close()


def test_batch_certificate_extracts_password_from_filename(tmp_path) -> None:
    cert_dir = tmp_path / "extrator"
    cert_dir.mkdir()

    b64_1 = _build_test_pfx("JOEL VIANA:60918654000100", "Joel LTDA", "", "abc9988", valid_days=100)
    b64_2 = _build_test_pfx("ARNALDO COELHO:11222333000144", "Arnaldo LTDA", "", "xyz7766", valid_days=150)

    (cert_dir / "60.918.654 JOEL VIANA_senha-abc9988.pfx").write_bytes(base64.b64decode(b64_1))
    (cert_dir / "ARNALDO COELHO_xyz7766-SENHA_1.pfx").write_bytes(base64.b64decode(b64_2))

    db = open_database(tmp_path / "fname_pwd.sqlite")
    try:
        from app.services.certificate import preview_certificates_batch

        res = preview_certificates_batch(db, folder_path=str(cert_dir), passwords=[])
        assert res["summary"] == {"create": 2, "update": 0, "skipped": 0, "error": 0, "total": 2}
    finally:
        db.close()


def test_batch_certificate_matches_by_email_and_name_when_no_document(tmp_path) -> None:
    cert_dir = tmp_path / "smart_match"
    cert_dir.mkdir()

    b64_email = _build_test_pfx("RAZAO DIFERENTE:12345678000190", "Razao Diferente", "unico@cliente.com", "s1", valid_days=90)
    b64_name = _build_test_pfx("PADARIA PAO QUENTE LTDA:98765432000110", "Padaria Pao Quente LTDA", "shared@contab.com", "s2", valid_days=90)

    (cert_dir / "by_email.pfx").write_bytes(base64.b64decode(b64_email))
    (cert_dir / "by_name.pfx").write_bytes(base64.b64decode(b64_name))

    db = open_database(tmp_path / "smart_match.sqlite")
    try:
        from app.services.certificate import commit_certificates_batch, preview_certificates_batch

        c_email = create_client(db, {"name": "João Silva", "whatsapp": "11999990001", "email": "unico@cliente.com"})
        c_name = create_client(db, {"name": "Padaria Pão Quente Ltda", "whatsapp": "11999990002", "email": "shared@contab.com"})
        # Another client sharing the same accountant email should prevent email-based false match
        create_client(db, {"name": "Outra Empresa", "whatsapp": "11999990003", "email": "shared@contab.com"})

        prev = preview_certificates_batch(db, folder_path=str(cert_dir), passwords=["s1", "s2"])
        assert prev["summary"] == {"create": 0, "update": 2, "skipped": 0, "error": 0, "total": 2}

        by_file = {r["filename"]: r for r in prev["rows"]}
        assert by_file["by_email.pfx"]["existing_client_id"] == c_email["id"]
        assert "(E-mail)" in by_file["by_email.pfx"]["reason"]
        assert by_file["by_name.pfx"]["existing_client_id"] == c_name["id"]
        assert "(Nome)" in by_file["by_name.pfx"]["reason"]

        committed = commit_certificates_batch(db, rows=prev["rows"])
        assert committed["updated"] == 2
        assert committed["created"] == 0
    finally:
        db.close()
