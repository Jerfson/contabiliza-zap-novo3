"""FastAPI application factory, static file serving, and periodic scheduler."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import os
import sqlite3
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse

if not __package__:
    _project_root = str(Path(__file__).resolve().parent.parent)
    if _project_root not in sys.path:
        sys.path.insert(0, _project_root)

from app.core.db import open_database
from app.core.errors import AppError
from app.routers import auth, clients, dispatch, licensing, receipts, settings, templates, webhooks
from app.services.cert_alerts import process_certificate_alerts
from app.services.dispatcher import process_failed_retries, process_rules_for_date
from app.services.provider import resolve_active_provider
from app.services.smtp import resolve_active_email_provider

logger = logging.getLogger("contabilizazap")

def resolve_public_dir() -> Path:
    """Resolve static frontend directory for source or frozen desktop executable."""
    env_dir = os.environ.get("CONTABILIZAZAP_PUBLIC_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    if getattr(sys, "frozen", False):
        exe_public = Path(sys.executable).resolve().parent / "public"
        if exe_public.is_dir():
            return exe_public
    return (Path(__file__).resolve().parent.parent / "public").resolve()


PUBLIC_DIR = resolve_public_dir()


async def _scheduler_loop(db: sqlite3.Connection) -> None:
    """Periodic background scheduler checking rules every 60 seconds."""
    while True:
        await asyncio.sleep(60)
        try:
            wa = resolve_active_provider(db)
            mail = resolve_active_email_provider(db)
            await process_rules_for_date(db, wa, {"respectTime": True}, mail)
            await process_certificate_alerts(db, wa, email_provider=mail)
            await process_failed_retries(db, wa, mail)
        except Exception:
            logger.exception("Erro no agendador periódico")


def create_app(
    db: sqlite3.Connection | None = None,
    provider: Any = None,
    email_provider: Any = None,
    *,
    enable_scheduler: bool = False,
) -> FastAPI:
    """Create and configure the ContabilizaZap FastAPI application."""
    conn = db if db is not None else open_database()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        task = None
        if enable_scheduler:
            task = asyncio.create_task(_scheduler_loop(conn))
        try:
            yield
        finally:
            if task is not None:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task

    app = FastAPI(title="ContabilizaZap", version="1.0.0", lifespan=lifespan)
    app.state.db = conn
    app.state.provider = provider
    app.state.email_provider = email_provider

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"error": exc.message})

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = exc.errors()
        msg = errors[0].get("msg", "Requisição inválida.") if errors else "Requisição inválida."
        return JSONResponse(status_code=400, content={"error": msg})

    app.include_router(auth.router)
    app.include_router(licensing.router)
    app.include_router(clients.router)
    app.include_router(templates.router)
    app.include_router(dispatch.router)
    app.include_router(receipts.router)
    app.include_router(settings.router)
    app.include_router(webhooks.router)

    @app.api_route("/api/{rest:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    async def api_not_found(rest: str) -> JSONResponse:
        return JSONResponse(status_code=404, content={"error": "Endpoint não encontrado."})

    @app.get("/{file_path:path}", include_in_schema=False)
    async def serve_static(file_path: str) -> Any:
        rel = "index.html" if not file_path else file_path
        target = (PUBLIC_DIR / rel).resolve()
        if not str(target).startswith(str(PUBLIC_DIR)) or not target.is_file():
            return PlainTextResponse("Não encontrado", status_code=404)
        return FileResponse(target)

    return app


if __name__ == "__main__":
    import uvicorn

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "3000"))
    application = create_app(enable_scheduler=True)
    print(f"ContabilizaZap (FastAPI) rodando em http://localhost:{port}")
    uvicorn.run(application, host=host, port=port)
