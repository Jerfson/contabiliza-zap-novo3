"""Pydantic schemas for message templates."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class TemplateCreate(BaseModel):
    title: str = ""
    category: str = ""
    body: str = ""


class TemplateUpdate(BaseModel):
    title: str | None = None
    category: str | None = None
    body: str | None = None


class TemplatePreviewRequest(BaseModel):
    body: str = ""
    vars: dict[str, Any] = {}
