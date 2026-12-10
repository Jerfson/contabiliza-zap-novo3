"""SMTP email provider service."""

from __future__ import annotations

import asyncio
import re
import smtplib
import sqlite3
import ssl
from email.message import EmailMessage
from typing import Any, Callable

from app.services.settings import get_raw_settings

EMAIL_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class SmtpEmailProvider:
    """Email provider over SMTP supporting starttls, tls, and none."""

    def __init__(
        self,
        *,
        host: str = "",
        port: int = 587,
        secure: str = "starttls",
        user: str = "",
        password: str = "",
        from_addr: str = "",
        timeout_seconds: float = 10.0,
        smtp_factory: Callable[..., Any] | None = None,
    ) -> None:
        self.channel = "email_smtp"
        self.host = str(host or "").strip()
        self.port = int(port or 587)
        self.secure = secure or "starttls"
        self.user = str(user or "").strip()
        self.password = str(password or "")
        self.from_addr = str(from_addr or "").strip()
        self.timeout_seconds = timeout_seconds
        self._smtp_factory = smtp_factory

    def _connect_sync(self) -> Any:
        if self._smtp_factory is not None:
            server = self._smtp_factory(
                host=self.host,
                port=self.port,
                secure=self.secure,
                timeout=self.timeout_seconds,
            )
        elif self.secure == "tls":
            context = ssl.create_default_context()
            server = smtplib.SMTP_SSL(self.host, self.port, timeout=self.timeout_seconds, context=context)
        else:
            server = smtplib.SMTP(self.host, self.port, timeout=self.timeout_seconds)

        server.ehlo()
        if self.secure == "starttls":
            context = ssl.create_default_context()
            server.starttls(context=context)
            server.ehlo()

        if self.user and self.password:
            server.login(self.user, self.password)
        return server

    def _test_connection_sync(self) -> dict[str, Any]:
        if not self.host or not self.from_addr:
            return {
                "ok": False,
                "message": "Preencha ao menos Servidor SMTP e E-mail remetente para testar.",
            }
        server = None
        try:
            server = self._connect_sync()
            server.quit()
            return {
                "ok": True,
                "message": f"Conexão SMTP autenticada com sucesso ({self.host}:{self.port}).",
            }
        except Exception as exc:
            return {"ok": False, "message": f"Falha na conexão SMTP: {exc}"}
        finally:
            if server is not None:
                try:
                    server.close()
                except Exception:
                    pass

    def _send_sync(self, *, client: dict[str, Any], message: str, subject: str) -> dict[str, Any]:
        to_addr = str((client or {}).get("email") or "").strip()
        if not to_addr:
            return {"ok": False, "channel": self.channel, "error": "Cliente sem e-mail cadastrado."}
        if not EMAIL_REGEX.match(to_addr):
            return {"ok": False, "channel": self.channel, "error": "E-mail do cliente inválido."}

        msg = EmailMessage()
        msg["From"] = self.from_addr
        msg["To"] = to_addr
        msg["Subject"] = str(subject)
        msg.set_content(str(message or ""), subtype="plain", charset="utf-8")

        server = None
        try:
            server = self._connect_sync()
            server.send_message(msg)
            server.quit()
            return {"ok": True, "channel": self.channel}
        except Exception as exc:
            return {"ok": False, "channel": self.channel, "error": str(exc)}
        finally:
            if server is not None:
                try:
                    server.close()
                except Exception:
                    pass

    async def test_connection(self) -> dict[str, Any]:
        return await asyncio.to_thread(self._test_connection_sync)

    async def send(
        self,
        *,
        client: dict[str, Any],
        message: str,
        subject: str = "Lembrete da Contabilidade",
    ) -> dict[str, Any]:
        return await asyncio.to_thread(
            self._send_sync,
            client=client,
            message=message,
            subject=subject,
        )


def resolve_active_email_provider(db: sqlite3.Connection) -> SmtpEmailProvider | None:
    """Return configured SmtpEmailProvider if enabled, else None."""
    cfg = get_raw_settings(db)
    if cfg["smtp_enabled"] and cfg["smtp_host"] and cfg["smtp_from"]:
        return SmtpEmailProvider(
            host=cfg["smtp_host"],
            port=cfg["smtp_port"],
            secure=cfg["smtp_secure"],
            user=cfg["smtp_user"],
            password=cfg["smtp_password"],
            from_addr=cfg["smtp_from"],
        )
    return None
