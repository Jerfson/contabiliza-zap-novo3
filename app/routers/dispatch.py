"""Dashboard, reminder rules, dispatch execution, and logs routes."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Body, Depends, Query, Request

from app.core.deps import (
    get_db,
    get_email_provider,
    get_provider,
    require_session,
)
from app.schemas.dispatch import (
    AdHocDispatchRequest,
    CertRenewalRequest,
    RetryFailedRequest,
    RuleCreate,
    RuleToggleRequest,
    RunCertAlertsRequest,
    RunRulesRequest,
)
from app.services.cert_alerts import (
    process_certificate_alerts,
    send_certificate_renewal_reminder,
)
from app.services.dispatcher import (
    AdHocJobManager,
    get_dashboard_stats,
    list_logs,
    process_rules_for_date,
    retry_dispatch_log,
    retry_failed_logs,
    send_adhoc,
)
from app.services.rules import create_rule, delete_rule, list_rules, toggle_rule

router = APIRouter(
    prefix="/api",
    tags=["dispatch"],
    dependencies=[Depends(require_session)],
)


@router.get("/dashboard")
def dashboard(
    days: int = 30,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return get_dashboard_stats(db, days=days)


@router.get("/rules")
def get_rules(db: sqlite3.Connection = Depends(get_db)) -> list[dict[str, Any]]:
    return list_rules(db)


@router.post("/rules", status_code=201)
def post_rule(
    body: RuleCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return create_rule(db, body.model_dump())


@router.patch("/rules/{rule_id}/toggle")
def patch_rule_toggle(
    rule_id: int,
    body: RuleToggleRequest = Body(default_factory=RuleToggleRequest),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return toggle_rule(db, rule_id, body.active)


@router.delete("/rules/{rule_id}")
def remove_rule(
    rule_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    return delete_rule(db, rule_id)


@router.post("/dispatch/run-rules")
async def post_run_rules(
    body: RunRulesRequest = Body(default_factory=RunRulesRequest),
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    options: dict[str, Any] = {"respectTime": body.respect_time}
    if body.day_of_month is not None:
        options["dayOfMonth"] = int(body.day_of_month)
    if body.competence:
        options["competence"] = body.competence
    return await process_rules_for_date(db, provider, options, email_provider)


def _get_adhoc_manager(request: Request) -> AdHocJobManager:
    manager = getattr(request.app.state, "adhoc_job_manager", None)
    if manager is None:
        manager = AdHocJobManager()
        request.app.state.adhoc_job_manager = manager
    return manager


@router.post("/dispatch/adhoc")
async def post_adhoc(
    body: AdHocDispatchRequest,
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    return await send_adhoc(db, provider, body.model_dump(exclude_unset=True), email_provider)


@router.post("/dispatch/adhoc/start")
async def post_adhoc_start(
    request: Request,
    body: AdHocDispatchRequest,
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    manager = _get_adhoc_manager(request)
    return manager.start(db, provider, body.model_dump(exclude_unset=True), email_provider)


@router.get("/dispatch/adhoc/status")
async def get_adhoc_status(request: Request) -> dict[str, Any]:
    return _get_adhoc_manager(request).get_status()


@router.post("/dispatch/adhoc/cancel")
async def post_adhoc_cancel(request: Request) -> dict[str, Any]:
    return _get_adhoc_manager(request).cancel()


@router.post("/dispatch/cert-renewal")
async def post_cert_renewal(
    body: CertRenewalRequest = Body(default_factory=CertRenewalRequest),
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    return await send_certificate_renewal_reminder(
        db,
        provider,
        client_ids=body.client_ids,
        days=body.days,
        email_provider=email_provider,
    )


@router.post("/dispatch/run-cert-alerts")
async def post_run_cert_alerts(
    body: RunCertAlertsRequest = Body(default_factory=RunCertAlertsRequest),
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    return await process_certificate_alerts(
        db,
        provider,
        force=body.force,
        email_provider=email_provider,
    )


@router.get("/logs")
def get_logs(
    clientId: str = "",
    category: str = "",
    status: str = "",
    competence: str = "",
    from_date: str = Query(default="", alias="from"),
    to: str = "",
    limit: int = 100,
    db: sqlite3.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_logs(
        db,
        client_id=clientId,
        category=category,
        status=status,
        competence=competence,
        date_from=from_date,
        date_to=to,
        limit=limit,
    )


@router.post("/logs/{log_id}/retry")
async def post_retry_log(
    log_id: int,
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    return await retry_dispatch_log(
        db,
        log_id,
        provider=provider,
        email_provider=email_provider,
    )


@router.post("/logs/retry-failed")
async def post_retry_failed_logs(
    body: RetryFailedRequest | None = None,
    db: sqlite3.Connection = Depends(get_db),
    provider: Any = Depends(get_provider),
    email_provider: Any = Depends(get_email_provider),
) -> dict[str, Any]:
    req = body or RetryFailedRequest()
    return await retry_failed_logs(
        db,
        client_id=req.client_id or "",
        category=req.category,
        competence=req.competence,
        date_from=req.date_from,
        date_to=req.date_to,
        provider=provider,
        email_provider=email_provider,
    )
