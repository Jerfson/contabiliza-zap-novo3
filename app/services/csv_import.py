"""Bulk CSV client import preview and commit service."""

from __future__ import annotations

import csv
import io
import json
import re
import sqlite3
import unicodedata
from datetime import datetime, timezone
from typing import Any

from app.core.errors import AppError
from app.services.clients import normalize_whatsapp, parse_tags

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 2000

CSV_TEMPLATE_SAMPLE = (
    "\n".join(
        [
            "nome,empresa,whatsapp,email,tags,cnpj",
            'João Silva,Mercado Central,11999990001,joao@mercado.com,"maquininha,simples",12.345.678/0001-90',
            "Maria Oliveira,Padaria Pão Quente,(11) 98888-0002,maria@padaria.com,imposto,98.765.432/0001-10",
        ]
    )
    + "\n"
)

HEADER_ALIASES = {
    "nome": "name",
    "cliente": "name",
    "name": "name",
    "empresa": "company",
    "razao_social": "company",
    "razao social": "company",
    "company": "company",
    "whatsapp": "whatsapp",
    "telefone": "whatsapp",
    "celular": "whatsapp",
    "fone": "whatsapp",
    "phone": "whatsapp",
    "email": "email",
    "e-mail": "email",
    "tags": "tags",
    "tag": "tags",
    "categorias": "tags",
    "documento": "document",
    "document": "document",
    "cnpj": "document",
    "cpf": "document",
    "cnpj/cpf": "document",
    "cnpj / cpf": "document",
    "certificado": "cert_valid_until",
    "validade_certificado": "cert_valid_until",
    "validade certificado": "cert_valid_until",
    "vencimento_certificado": "cert_valid_until",
    "vencimento certificado": "cert_valid_until",
    "cert_valid_until": "cert_valid_until",
}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _normalize_header_key(raw: str) -> str:
    text = str(raw or "").strip().lower()
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _normalize_document(raw: str) -> str:
    """Format 14-digit CNPJ or 11-digit CPF, or return trimmed raw value."""
    text = str(raw or "").strip()
    if not text:
        return ""
    digits = re.sub(r"\D", "", text)
    if len(digits) == 14:
        return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:14]}"
    if len(digits) == 11:
        return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:11]}"
    return text


def _normalize_cert_date(raw: str) -> str:
    """Parse YYYY-MM-DD or DD/MM/YYYY into YYYY-MM-DD, or return empty if blank."""
    text = str(raw or "").strip()
    if not text:
        return ""
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise AppError("Data de validade do certificado inválida (use DD/MM/AAAA ou AAAA-MM-DD).", 400)


def _detect_delimiter(header_line: str) -> str:
    return ";" if header_line.count(";") > header_line.count(",") else ","


def _parse_csv_line(line: str, delimiter: str) -> list[str]:
    reader = csv.reader(io.StringIO(line), delimiter=delimiter, quotechar='"', doublequote=True)
    row = next(reader, [])
    return [cell.strip() for cell in row]


def preview_clients_csv(db: sqlite3.Connection, csv_text: str | None) -> dict[str, Any]:
    """Parse CSV text and classify each row as valid, duplicate, or invalid."""
    raw = str(csv_text or "").lstrip("\ufeff")
    if not raw.strip():
        raise AppError("O arquivo CSV está vazio.", 400)
    if len(raw.encode("utf-8")) > MAX_BYTES:
        raise AppError("O arquivo CSV excede o limite máximo de 2 MB.", 400)

    lines = [line.rstrip() for line in raw.splitlines() if line.strip()]
    if len(lines) < 2:
        raise AppError("O CSV precisa conter cabeçalho e pelo menos uma linha de dados.", 400)
    if len(lines) - 1 > MAX_ROWS:
        raise AppError(f"O CSV excede o limite máximo de {MAX_ROWS} linhas.", 400)

    delimiter = _detect_delimiter(lines[0])
    raw_headers = _parse_csv_line(lines[0], delimiter)
    mapped_headers = [HEADER_ALIASES.get(_normalize_header_key(h)) for h in raw_headers]

    if "name" not in mapped_headers or ("whatsapp" not in mapped_headers and "document" not in mapped_headers):
        raise AppError('Cabeçalho inválido: as colunas "nome" e "whatsapp" (ou "cnpj") são obrigatórias.', 400)

    existing_set = {r["whatsapp"] for r in db.execute("SELECT whatsapp FROM clients WHERE whatsapp IS NOT NULL AND whatsapp != ''").fetchall()}
    seen_in_csv: set[str] = set()

    rows: list[dict[str, Any]] = []
    valid = 0
    duplicate = 0
    invalid = 0

    for idx in range(1, len(lines)):
        cols = _parse_csv_line(lines[idx], delimiter)
        record: dict[str, Any] = {
            "name": "",
            "company": "",
            "whatsapp": "",
            "email": "",
            "document": "",
            "cert_valid_until": "",
            "tags": [],
        }

        for col_idx, field in enumerate(mapped_headers):
            if not field:
                continue
            val = cols[col_idx] if col_idx < len(cols) else ""
            if field == "tags":
                record["tags"] = parse_tags(val)
            else:
                record[field] = str(val).strip()

        record["document"] = _normalize_document(record["document"])

        line_num = idx + 1
        if not record["name"]:
            invalid += 1
            rows.append({"line": line_num, "status": "invalid", "reason": "Nome obrigatório ausente", "data": record})
            continue

        try:
            record["cert_valid_until"] = _normalize_cert_date(record["cert_valid_until"])
        except AppError as err:
            invalid += 1
            rows.append({"line": line_num, "status": "invalid", "reason": err.message, "data": record})
            continue

        has_document = bool(record["document"])
        try:
            normalized_phone = normalize_whatsapp(record["whatsapp"], allow_empty=has_document)
            record["whatsapp"] = normalized_phone or ""
        except AppError as err:
            invalid += 1
            rows.append({"line": line_num, "status": "invalid", "reason": err.message, "data": record})
            continue

        if normalized_phone and normalized_phone in existing_set:
            duplicate += 1
            rows.append({"line": line_num, "status": "duplicate", "reason": "WhatsApp já cadastrado na base", "data": record})
            continue

        if normalized_phone and normalized_phone in seen_in_csv:
            duplicate += 1
            rows.append({"line": line_num, "status": "duplicate", "reason": "WhatsApp duplicado no próprio CSV", "data": record})
            continue

        if normalized_phone:
            seen_in_csv.add(normalized_phone)
        valid += 1
        rows.append({"line": line_num, "status": "valid", "reason": "", "data": record})

    return {
        "delimiter": delimiter,
        "summary": {
            "total": len(rows),
            "valid": valid,
            "duplicate": duplicate,
            "invalid": invalid,
        },
        "rows": rows,
    }


def commit_clients_csv(db: sqlite3.Connection, csv_text: str | None) -> dict[str, Any]:
    """Insert only valid CSV rows in a SQLite transaction."""
    preview = preview_clients_csv(db, csv_text)
    valid_rows = [r for r in preview["rows"] if r["status"] == "valid"]

    if valid_rows:
        now = _utc_now_iso()
        records = [
            (
                r["data"]["name"],
                r["data"]["company"],
                r["data"]["whatsapp"] or None,
                r["data"]["email"],
                r["data"]["document"],
                r["data"]["cert_valid_until"],
                json.dumps(r["data"]["tags"]),
                now,
                now,
            )
            for r in valid_rows
        ]
        try:
            db.executemany(
                """
                INSERT INTO clients (name, company, whatsapp, email, document, cert_valid_until, tags, active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                records,
            )
            db.commit()
        except Exception:
            db.rollback()
            raise

    return {
        "imported": len(valid_rows),
        "skipped": preview["summary"]["duplicate"] + preview["summary"]["invalid"],
        "summary": preview["summary"],
    }
