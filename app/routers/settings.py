"""Application settings and provider connection test routes."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Body, Depends

from app.core.deps import get_db, require_session
from app.schemas.settings import (
    EvolutionTestRequest,
    EvolutionWebhookConfigRequest,
    SettingsUpdate,
    SmtpTestRequest,
)
from app.services.provider import EvolutionWhatsappProvider
from app.services.settings import get_public_settings, get_raw_settings, update_settings
from app.services.smtp import SmtpEmailProvider

router = APIRouter(
    prefix="/api/settings",
    tags=["settings"],
    dependencies=[Depends(require_session)],
)


@router.get("")
def get_settings(db: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return get_public_settings(db)


@router.put("")
def put_settings(
    body: SettingsUpdate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return update_settings(db, body.model_dump(exclude_unset=True))


@router.post("/test-evolution")
async def test_evolution(
    body: EvolutionTestRequest = Body(default_factory=EvolutionTestRequest),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    saved = get_raw_settings(db)
    evo = EvolutionWhatsappProvider(
        base_url=body.evolution_url or saved["evolution_url"],
        instance=body.evolution_instance or saved["evolution_instance"],
        api_key=body.evolution_api_key or saved["evolution_api_key"],
    )
    return await evo.test_connection()


@router.post("/evolution/connect")
async def connect_evolution(
    body: EvolutionTestRequest = Body(default_factory=EvolutionTestRequest),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    saved = get_raw_settings(db)
    evo = EvolutionWhatsappProvider(
        base_url=body.evolution_url or saved["evolution_url"],
        instance=body.evolution_instance or saved["evolution_instance"],
        api_key=body.evolution_api_key or saved["evolution_api_key"],
    )
    return await evo.connect_instance()


@router.post("/evolution/logout")
async def logout_evolution(
    body: EvolutionTestRequest = Body(default_factory=EvolutionTestRequest),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    saved = get_raw_settings(db)
    evo = EvolutionWhatsappProvider(
        base_url=body.evolution_url or saved["evolution_url"],
        instance=body.evolution_instance or saved["evolution_instance"],
        api_key=body.evolution_api_key or saved["evolution_api_key"],
    )
    return await evo.logout_instance()


@router.post("/evolution/webhook")
async def configure_evolution_webhook(
    body: EvolutionWebhookConfigRequest = Body(default_factory=EvolutionWebhookConfigRequest),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    saved = get_raw_settings(db)
    evo = EvolutionWhatsappProvider(
        base_url=body.evolution_url or saved["evolution_url"],
        instance=body.evolution_instance or saved["evolution_instance"],
        api_key=body.evolution_api_key or saved["evolution_api_key"],
    )
    return await evo.set_webhook(
        webhook_url=body.webhook_url,
        webhook_secret=saved["evolution_webhook_secret"],
    )


@router.post("/test-smtp")
async def test_smtp(
    body: SmtpTestRequest = Body(default_factory=SmtpTestRequest),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    saved = get_raw_settings(db)
    smtp = SmtpEmailProvider(
        host=body.smtp_host if body.smtp_host is not None else saved["smtp_host"],
        port=body.smtp_port if body.smtp_port is not None else saved["smtp_port"],
        secure=body.smtp_secure if body.smtp_secure is not None else saved["smtp_secure"],
        user=body.smtp_user if body.smtp_user is not None else saved["smtp_user"],
        password=body.smtp_password or saved["smtp_password"],
        from_addr=body.smtp_from if body.smtp_from is not None else saved["smtp_from"],
    )
    return await smtp.test_connection()
