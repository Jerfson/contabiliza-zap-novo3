"""Pydantic schemas for competence receipt tracking."""

from __future__ import annotations

from pydantic import BaseModel


class ReceiptMarkRequest(BaseModel):
    competence: str = ""
    notes: str = ""


class ReceiptRejectRequest(BaseModel):
    competence: str = ""
    notify: bool = False
