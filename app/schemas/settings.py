"""Pydantic schemas for application settings and provider tests."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class SettingsUpdate(BaseModel):
    provider_mode: str | None = None
    evolution_runtime_mode: str | None = None
    evolution_url: str | None = None
    evolution_instance: str | None = None
    evolution_api_key: str | None = None
    evolution_webhook_secret: str | None = None
    smtp_enabled: bool | None = None
    smtp_host: str | None = None
    smtp_port: Any = None
    smtp_secure: str | None = None
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    cert_auto_enabled: bool | None = None
    cert_auto_milestones: list[int] | str | None = None
    adhoc_batch_size: Any = None
    adhoc_block_pause_min_seconds: Any = None
    adhoc_block_pause_max_seconds: Any = None


class EvolutionTestRequest(BaseModel):
    evolution_url: str | None = None
    evolution_instance: str | None = None
    evolution_api_key: str | None = None


class EvolutionWebhookConfigRequest(EvolutionTestRequest):
    webhook_url: str = ""
    evolution_webhook_secret: str | None = None


class SmtpTestRequest(BaseModel):
    smtp_host: str | None = None
    smtp_port: Any = None
    smtp_secure: str | None = None
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
