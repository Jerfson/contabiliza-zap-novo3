"""Pydantic schemas for reminder rules and dispatches."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RuleCreate(BaseModel):
    name: str = ""
    template_id: Any = None
    day_of_month: Any = None
    send_time: str = "00:00"
    target_tag: str = ""
    category: str | None = None


class RuleUpdate(RuleCreate):
    pass


class RuleToggleRequest(BaseModel):
    active: bool | None = None


class RunRulesRequest(BaseModel):
    day_of_month: Any = None
    competence: str | None = None
    respect_time: bool = True


class AdHocDispatchRequest(BaseModel):
    template_id: int | None = None
    custom_body: str | None = None
    category: str | None = None
    tag: str = ""
    client_ids: list[int] | None = None
    competence: str = ""
    vencimento: str = ""


class CertRenewalRequest(BaseModel):
    client_ids: list[int] = []
    days: int = 30


class RunCertAlertsRequest(BaseModel):
    force: bool = False


class RetryFailedRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    client_id: int | str | None = None
    category: str = ""
    competence: str = ""
    date_from: str = Field(default="", alias="from")
    date_to: str = Field(default="", alias="to")
