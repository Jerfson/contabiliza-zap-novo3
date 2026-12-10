"""Router for competence receipt tracking endpoints."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from app.core.deps import get_db, get_provider, require_session
from app.schemas.receipts import ReceiptMarkRequest, ReceiptRejectRequest
from app.services.receipts import list_receipts, mark_received, reject_receipt, unmark_received

router = APIRouter(
    prefix="/api/receipts",
    tags=["receipts"],
    dependencies=[Depends(require_session)],
)


@router.get("")
def get_receipts(
    competence: str = "",
    status: str = "all",
    tag: str = "",
    q: str = "",
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return list_receipts(db, competence=competence, status=status, tag=tag, q=q)


@router.put("/{client_id}")
def put_receipt(
    client_id: int,
    body: ReceiptMarkRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return mark_received(db, client_id, competence=body.competence, notes=body.notes)


@router.delete("/{client_id}")
def delete_receipt(
    client_id: int,
    competence: str = "",
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return unmark_received(db, client_id, competence=competence)


@router.post("/{client_id}/reject")
async def post_reject_receipt(
    client_id: int,
    body: ReceiptRejectRequest,
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
) -> dict[str, Any]:
    return await reject_receipt(
        db,
        client_id,
        competence=body.competence,
        notify=body.notify,
        provider=provider,
    )
