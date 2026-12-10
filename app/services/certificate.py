"""A1 Digital Certificate (.pfx/.p12) in-memory parser."""

from __future__ import annotations

import base64
import re
import sqlite3
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography import x509
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import ExtensionOID, NameOID

from app.core.errors import AppError

MAX_CERT_BYTES = 1024 * 1024  # 1 MB
_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")


def _format_cnpj(digits: str) -> str:
    return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:14]}"


def _format_cpf(digits: str) -> str:
    return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:11]}"


def _extract_document_from_text(text: str) -> dict[str, str]:
    s = str(text or "")
    cnpj_match = re.search(r"\b(\d{14})\b", s)
    if cnpj_match:
        return {"document": _format_cnpj(cnpj_match.group(1)), "documentType": "CNPJ"}
    cpf_match = re.search(r"\b(\d{11})\b", s)
    if cpf_match:
        return {"document": _format_cpf(cpf_match.group(1)), "documentType": "CPF"}
    return {"document": "", "documentType": ""}


def _get_name_attr(cert: x509.Certificate, oid: x509.ObjectIdentifier) -> str:
    attrs = cert.subject.get_attributes_for_oid(oid)
    return str(attrs[0].value).strip() if attrs else ""


def _extract_email_from_cert(cert: x509.Certificate) -> str:
    email_attr = _get_name_attr(cert, NameOID.EMAIL_ADDRESS)
    if email_attr:
        return email_attr

    try:
        san = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME).value
        for name in san:
            if isinstance(name, x509.RFC822Name):
                return str(name.value).strip()
            val = getattr(name, "value", None)
            if isinstance(val, (bytes, bytearray)):
                decoded = val.decode("utf-8", errors="ignore")
                match = _EMAIL_RE.search(decoded)
                if match:
                    return match.group(0)
            elif isinstance(val, str) and "@" in val:
                match = _EMAIL_RE.search(val)
                if match:
                    return match.group(0)
    except x509.ExtensionNotFound:
        pass
    return ""


def _select_leaf_certificate(
    primary: x509.Certificate | None,
    additional: list[x509.Certificate],
) -> x509.Certificate:
    candidates = [c for c in ([primary] + list(additional)) if c is not None]
    if not candidates:
        raise ValueError("Nenhum certificado X.509 encontrado no arquivo.")

    for cert in candidates:
        try:
            bc = cert.extensions.get_extension_for_oid(ExtensionOID.BASIC_CONSTRAINTS).value
            if not bc.ca:
                return cert
        except x509.ExtensionNotFound:
            return cert
    return candidates[0]


def _parse_a1_bytes(raw_bytes: bytes, password: str = "") -> dict[str, Any]:
    """Parse raw PKCS#12 (.pfx/.p12) bytes in memory and extract holder metadata."""
    if len(raw_bytes) == 0:
        raise AppError("Arquivo de certificado vazio ou inválido.", 400)
    if len(raw_bytes) > MAX_CERT_BYTES:
        raise AppError("O arquivo de certificado excede o limite de 1 MB.", 400)

    try:
        pwd_bytes = str(password or "").encode("utf-8") if password is not None else b""
        _, primary_cert, additional_certs = pkcs12.load_key_and_certificates(raw_bytes, pwd_bytes)
        cert = _select_leaf_certificate(primary_cert, additional_certs or [])
    except Exception as exc:
        raise AppError("Senha incorreta ou arquivo de certificado A1 inválido.", 400) from exc

    raw_cn = _get_name_attr(cert, NameOID.COMMON_NAME)
    raw_org = _get_name_attr(cert, NameOID.ORGANIZATION_NAME)

    clean_name = raw_cn
    doc_info = {"document": "", "documentType": ""}
    if ":" in raw_cn:
        parts = raw_cn.split(":")
        maybe_doc = _extract_document_from_text(parts[-1])
        if maybe_doc["document"]:
            doc_info = maybe_doc
            clean_name = ":".join(parts[:-1]).strip()

    if not doc_info["document"]:
        serial_val = _get_name_attr(cert, NameOID.SERIAL_NUMBER)
        doc_info = _extract_document_from_text(serial_val or raw_cn)

    not_after = cert.not_valid_after_utc
    cert_valid_until = not_after.strftime("%Y-%m-%d")
    expired = not_after < datetime.now(timezone.utc)

    company = raw_org or (clean_name if doc_info["documentType"] == "CNPJ" else "")
    email = _extract_email_from_cert(cert)

    return {
        "name": clean_name or company or "Titular do Certificado",
        "company": company,
        "document": doc_info["document"],
        "documentType": doc_info["documentType"],
        "email": email,
        "certValidUntil": cert_valid_until,
        "expired": expired,
    }


def parse_a1_certificate(file_base64: str | None, password: str = "") -> dict[str, Any]:
    """Parse an A1 (.pfx/.p12) certificate in memory and extract holder metadata."""
    clean_b64 = re.sub(r"^data:[^;]+;base64,", "", str(file_base64 or "")).strip()
    if not clean_b64:
        raise AppError("Selecione um arquivo de certificado (.pfx ou .p12).", 400)

    try:
        raw_bytes = base64.b64decode(clean_b64, validate=True)
    except Exception as exc:
        raise AppError("Arquivo de certificado vazio ou inválido.", 400) from exc

    return _parse_a1_bytes(raw_bytes, password)


def _normalize_doc_digits(value: str) -> str:
    return re.sub(r"\D", "", str(value or ""))


def _normalize_match_name(value: str) -> str:
    """Normalize client/holder name for fallback matching (strip accents and punctuation)."""
    text = str(value or "").strip().lower()
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFD", text)
    ascii_text = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    cleaned = re.sub(r"[^a-z0-9]+", " ", ascii_text).strip()
    return cleaned


def _extract_candidate_passwords_from_filename(filename: str) -> list[str]:
    """Extract candidate A1 passwords embedded in certificate filenames."""
    stem = Path(filename or "").stem
    candidates: list[str] = []
    for match in re.finditer(r"senha[\s\-_:]+([A-Za-z0-9@#$%&*!]+?)(?:_\d+|\s*\(\d+\))?$", stem, re.I):
        candidates.append(match.group(1))
    for match in re.finditer(r"senha[\s\-_:]+([A-Za-z0-9@#$%&*!]+)", stem, re.I):
        candidates.append(match.group(1))
    for match in re.finditer(r"([A-Za-z0-9@#$%&*!]+)[\s\-_:]+senha", stem, re.I):
        candidates.append(match.group(1))
    for token in re.findall(r"\d{4,14}", stem):
        candidates.append(token)
    return candidates


def _parse_a1_with_passwords(raw_bytes: bytes, passwords: list[str], filename: str = "") -> dict[str, Any]:
    """Try opening PKCS#12 bytes against filename-derived, user-supplied, and default passwords."""
    ordered: list[str] = []
    for pwd in (
        _extract_candidate_passwords_from_filename(filename)
        + [str(p) for p in passwords if p is not None]
        + ["20262026", "20252025", "20242024", "123456", "12345678", ""]
    ):
        if pwd not in ordered:
            ordered.append(pwd)

    last_err: AppError | None = None
    for pwd in ordered:
        try:
            return _parse_a1_bytes(raw_bytes, pwd)
        except AppError as exc:
            last_err = exc
    raise last_err or AppError("Senha incorreta ou arquivo de certificado A1 inválido.", 400)


def _collect_batch_certificate_sources(
    *,
    folder_path: str = "",
    recursive: bool = True,
    items: list[dict[str, Any]] | None = None,
) -> list[tuple[str, bytes | None, str]]:
    """Collect (display_name, raw_bytes, read_error) tuples from a folder or uploaded items."""
    sources: list[tuple[str, bytes | None, str]] = []
    clean_folder = str(folder_path or "").strip()
    if clean_folder:
        root = Path(clean_folder).expanduser()
        if not root.exists() or not root.is_dir():
            raise AppError("Pasta não encontrada. Verifique o caminho informado.", 400)
        iterator = root.rglob("*") if recursive else root.iterdir()
        files = sorted(
            (p for p in iterator if p.is_file() and p.suffix.lower() in (".pfx", ".p12")),
            key=lambda p: str(p).lower(),
        )
        if not files:
            raise AppError("Nenhum arquivo .pfx ou .p12 encontrado na pasta informada.", 400)
        for p in files:
            rel_name = str(p.relative_to(root))
            try:
                sources.append((rel_name, p.read_bytes(), ""))
            except OSError as exc:
                sources.append((rel_name, None, f"Erro ao ler arquivo: {exc}"))
        return sources

    upload_items = items or []
    if not upload_items:
        raise AppError("Informe o caminho da pasta ou selecione os arquivos .pfx/.p12.", 400)
    for item in upload_items:
        fname = str(item.get("filename") or "certificado.pfx").strip() or "certificado.pfx"
        clean_b64 = re.sub(r"^data:[^;]+;base64,", "", str(item.get("fileBase64") or "")).strip()
        if not clean_b64:
            sources.append((fname, None, "Arquivo vazio ou inválido."))
            continue
        try:
            sources.append((fname, base64.b64decode(clean_b64, validate=True), ""))
        except Exception:
            sources.append((fname, None, "Arquivo base64 inválido."))
    return sources


def preview_certificates_batch(
    db: sqlite3.Connection,
    *,
    folder_path: str = "",
    recursive: bool = True,
    items: list[dict[str, Any]] | None = None,
    passwords: list[str] | None = None,
) -> dict[str, Any]:
    """Scan a folder or uploaded .pfx/.p12 files and match holders against existing clients."""
    from app.services.clients import list_clients

    sources = _collect_batch_certificate_sources(
        folder_path=folder_path,
        recursive=recursive,
        items=items,
    )
    pwd_list = [str(p) for p in (passwords or []) if str(p) != ""]

    existing_by_doc: dict[str, dict[str, Any]] = {}
    existing_by_email: dict[str, list[dict[str, Any]]] = {}
    existing_by_name: dict[str, list[dict[str, Any]]] = {}

    for client in list_clients(db, status="all"):
        digits = _normalize_doc_digits(client.get("document") or "")
        if digits and digits not in existing_by_doc:
            existing_by_doc[digits] = client
        elif not digits:
            email_key = str(client.get("email") or "").strip().lower()
            if email_key:
                existing_by_email.setdefault(email_key, []).append(client)
            for raw_label in (client.get("name") or "", client.get("company") or ""):
                name_key = _normalize_match_name(raw_label)
                if name_key:
                    bucket = existing_by_name.setdefault(name_key, [])
                    if client not in bucket:
                        bucket.append(client)

    rows: list[dict[str, Any]] = []
    seen_docs: dict[str, int] = {}
    summary = {"create": 0, "update": 0, "skipped": 0, "error": 0, "total": len(sources)}

    for filename, raw_bytes, read_error in sources:
        if read_error or raw_bytes is None:
            summary["error"] += 1
            rows.append(
                {
                    "filename": filename,
                    "action": "error",
                    "existing_client_id": None,
                    "name": "",
                    "company": "",
                    "document": "",
                    "email": "",
                    "cert_valid_until": "",
                    "expired": False,
                    "reason": read_error or "Arquivo inválido.",
                }
            )
            continue

        try:
            parsed = _parse_a1_with_passwords(raw_bytes, pwd_list, filename=filename)
        except AppError as exc:
            summary["error"] += 1
            rows.append(
                {
                    "filename": filename,
                    "action": "error",
                    "existing_client_id": None,
                    "name": "",
                    "company": "",
                    "document": "",
                    "email": "",
                    "cert_valid_until": "",
                    "expired": False,
                    "reason": exc.message,
                }
            )
            continue

        doc_digits = _normalize_doc_digits(parsed["document"])
        if doc_digits and doc_digits in seen_docs:
            prev_idx = seen_docs[doc_digits]
            prev_row = rows[prev_idx]
            if parsed["certValidUntil"] > prev_row["cert_valid_until"]:
                prev_action = prev_row["action"]
                if prev_action in ("create", "update"):
                    summary[prev_action] -= 1
                prev_row["action"] = "skipped"
                prev_row["reason"] = "Substituído por certificado mais recente do mesmo CNPJ/CPF na pasta."
                summary["skipped"] += 1
            else:
                summary["skipped"] += 1
                rows.append(
                    {
                        "filename": filename,
                        "action": "skipped",
                        "existing_client_id": None,
                        "name": parsed["name"],
                        "company": parsed["company"],
                        "document": parsed["document"],
                        "email": parsed["email"],
                        "cert_valid_until": parsed["certValidUntil"],
                        "expired": parsed["expired"],
                        "reason": "Duplicado na pasta (já existe certificado mais recente/igual para este CNPJ/CPF).",
                    }
                )
                continue

        matched = existing_by_doc.get(doc_digits) if doc_digits else None
        match_via = "CNPJ/CPF"
        if matched is None:
            cert_email = str(parsed.get("email") or "").strip().lower()
            email_candidates = existing_by_email.get(cert_email, []) if cert_email else []
            if len(email_candidates) == 1:
                matched = email_candidates[0]
                match_via = "E-mail"
        if matched is None:
            for raw_label in (parsed.get("name") or "", parsed.get("company") or ""):
                name_key = _normalize_match_name(raw_label)
                name_candidates = existing_by_name.get(name_key, []) if name_key else []
                if len(name_candidates) == 1:
                    matched = name_candidates[0]
                    match_via = "Nome"
                    break

        if matched is not None:
            action = "update"
            summary["update"] += 1
            reason = f"Atualizará cliente existente ({match_via}): {matched['name']}"
            existing_id = matched["id"]
        else:
            action = "create"
            summary["create"] += 1
            reason = "Novo cliente (WhatsApp opcional)"
            existing_id = None

        row_idx = len(rows)
        if doc_digits:
            seen_docs[doc_digits] = row_idx

        rows.append(
            {
                "filename": filename,
                "action": action,
                "existing_client_id": existing_id,
                "name": parsed["name"],
                "company": parsed["company"],
                "document": parsed["document"],
                "email": parsed["email"],
                "cert_valid_until": parsed["certValidUntil"],
                "expired": parsed["expired"],
                "reason": reason,
            }
        )

    return {"summary": summary, "rows": rows}


def commit_certificates_batch(
    db: sqlite3.Connection,
    *,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Create or update clients from approved batch certificate preview rows."""
    from app.services.clients import create_client, get_client_by_id, update_client

    created = 0
    updated = 0
    skipped = 0
    errors: list[dict[str, Any]] = []

    for row in rows:
        action = str(row.get("action") or "").strip()
        if action not in ("create", "update"):
            skipped += 1
            continue

        try:
            if action == "update":
                client_id = int(row["existing_client_id"])
                current = get_client_by_id(db, client_id)
                if not current:
                    raise AppError("Cliente vinculado não encontrado.", 404)
                merged_tags = list(current["tags"])
                if "certificado-a1" not in merged_tags:
                    merged_tags.append("certificado-a1")
                update_payload: dict[str, Any] = {
                    "cert_valid_until": str(row.get("cert_valid_until") or "").strip(),
                    "tags": merged_tags,
                }
                if not current["document"] and row.get("document"):
                    update_payload["document"] = str(row["document"]).strip()
                if not current["email"] and row.get("email"):
                    update_payload["email"] = str(row["email"]).strip()
                update_client(db, client_id, update_payload)
                updated += 1
            else:
                create_client(
                    db,
                    {
                        "name": str(row.get("name") or "").strip() or "Titular do Certificado",
                        "company": str(row.get("company") or "").strip(),
                        "whatsapp": "",
                        "email": str(row.get("email") or "").strip(),
                        "document": str(row.get("document") or "").strip(),
                        "cert_valid_until": str(row.get("cert_valid_until") or "").strip(),
                        "tags": ["certificado-a1"],
                        "active": True,
                        "allow_empty_whatsapp": True,
                    },
                )
                created += 1
        except Exception as exc:
            errors.append(
                {
                    "name": row.get("name") or "",
                    "document": row.get("document") or "",
                    "error": getattr(exc, "message", str(exc)),
                }
            )

    return {"created": created, "updated": updated, "skipped": skipped, "errors": errors}
