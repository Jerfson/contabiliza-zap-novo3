"""Offline licensing status and activation endpoints."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.deps import get_db
from app.services.licensing import activate_license, get_license_status, is_license_enforced

router = APIRouter(prefix="/api/license", tags=["licensing"])


class ActivateLicenseRequest(BaseModel):
    license_key: str = Field(..., min_length=1)


@router.get("/status")
async def license_status(db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    """Return current license status and machine HWID."""
    status = get_license_status(db)
    status["enforced"] = is_license_enforced()
    return status


@router.post("/activate")
async def license_activate(
    payload: ActivateLicenseRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    """Validate and activate an offline license key for this machine."""
    status = activate_license(db, payload.license_key)
    status["enforced"] = is_license_enforced()
    return status
