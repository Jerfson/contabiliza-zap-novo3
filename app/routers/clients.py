"""Client management, CSV import, and A1 certificate parsing routes."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Response

from app.core.deps import get_db, require_session
from app.schemas.clients import (
    BatchCertificateCommitRequest,
    BatchCertificatePreviewRequest,
    ClientCreate,
    ClientUpdate,
    CsvImportRequest,
    ParseCertificateRequest,
)
from app.services.certificate import (
    commit_certificates_batch,
    parse_a1_certificate,
    preview_certificates_batch,
)
from app.services.clients import (
    create_client,
    delete_or_deactivate_client,
    list_clients,
    update_client,
)
from app.services.csv_import import (
    CSV_TEMPLATE_SAMPLE,
    commit_clients_csv,
    preview_clients_csv,
)

router = APIRouter(
    prefix="/api/clients",
    tags=["clients"],
    dependencies=[Depends(require_session)],
)


@router.get("")
def get_clients(
    search: str = "",
    status: str = "all",
    tag: str = "",
    db: sqlite3.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_clients(db, search=search, status=status, tag=tag)


@router.post("", status_code=201)
def post_client(
    body: ClientCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return create_client(db, body.model_dump())


@router.get("/import/template")
def get_csv_template() -> Response:
    return Response(
        content=CSV_TEMPLATE_SAMPLE,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="modelo-clientes.csv"'},
    )


@router.post("/import/preview")
def post_csv_preview(
    body: CsvImportRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return preview_clients_csv(db, body.csvText)


@router.post("/import/commit")
def post_csv_commit(
    body: CsvImportRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return commit_clients_csv(db, body.csvText)


@router.post("/parse-certificate")
def post_parse_certificate(body: ParseCertificateRequest) -> dict[str, Any]:
    return parse_a1_certificate(body.fileBase64, body.password)


@router.post("/certificates/batch-preview")
def post_certificates_batch_preview(
    body: BatchCertificatePreviewRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return preview_certificates_batch(
        db,
        folder_path=body.folderPath,
        recursive=body.recursive,
        items=[item.model_dump() for item in body.items],
        passwords=body.passwords,
    )


@router.post("/certificates/batch-commit")
def post_certificates_batch_commit(
    body: BatchCertificateCommitRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return commit_certificates_batch(
        db,
        rows=[row.model_dump() for row in body.rows],
    )


@router.put("/{client_id}")
def put_client(
    client_id: int,
    body: ClientUpdate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return update_client(db, client_id, body.model_dump(exclude_unset=True))


@router.delete("/{client_id}")
def remove_client(
    client_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return delete_or_deactivate_client(db, client_id)
