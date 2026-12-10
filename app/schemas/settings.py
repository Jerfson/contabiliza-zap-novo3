"""Pydantic schemas for application settings and provider tests."""

from __future__ import annotations

from pydantic import BaseModel


class SettingsUpdate(BaseModel):
    provider_mode: str | None = None
    evolution_runtime_mode: str | None = None
    evolution_url: str | None = None
    evolution_instance: str | None = None
    evolution_api_key: str | None = None
    evolution_webhook_secret: str | None = None
    cert_auto_enabled: bool | None = None
    cert_auto_milestones: list[int] | str | None = None


class EvolutionTestRequest(BaseModel):
    evolution_url: str | None = None
    evolution_instance: str | None = None
    evolution_api_key: str | None = None


class EvolutionWebhookConfigRequest(EvolutionTestRequest):
    webhook_url: str = ""
    evolution_webhook_secret: str | None = None
