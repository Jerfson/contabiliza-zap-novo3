"""WhatsApp provider implementations (local wa.me and Evolution API v2)."""

from __future__ import annotations

import asyncio
import re
import sqlite3
from typing import Any, Callable
from urllib.parse import quote

import httpx

from app.core.errors import AppError
from app.services.settings import get_raw_settings


def _format_evolution_error_item(item: Any) -> str:
    if isinstance(item, dict) and item.get("exists") is False:
        number = str(item.get("number") or item.get("jid") or "").split("@")[0]
        return (
            f"Número {number} não possui WhatsApp ativo (verifique o DDI 55, DDD e dígitos)."
            if number
            else "Número não possui WhatsApp ativo (verifique o DDI 55, DDD e dígitos)."
        )
    return str(item)


def build_whatsapp_link(whatsapp: str, message: str) -> str:
    """Build a direct wa.me link with URL-encoded message."""
    digits = re.sub(r"\D", "", str(whatsapp or ""))
    return f"https://wa.me/{digits}?text={quote(str(message or ''), safe='')}"


class LocalWhatsappProvider:
    """Default local provider that logs dispatches and returns wa.me links."""

    def __init__(self, *, simulate_failure: bool = False) -> None:
        self.channel = "whatsapp_local"
        self.simulate_failure = simulate_failure

    async def send(self, *, client: dict[str, Any], message: str, category: str = "") -> dict[str, Any]:
        if self.simulate_failure:
            return {
                "ok": False,
                "channel": self.channel,
                "error": "Falha simulada no provedor de mensagens.",
            }
        digits = re.sub(r"\D", "", str(client.get("whatsapp") or ""))
        if not digits:
            return {
                "ok": False,
                "channel": self.channel,
                "error": "Cliente sem WhatsApp cadastrado.",
            }
        return {
            "ok": True,
            "channel": self.channel,
            "link": build_whatsapp_link(client["whatsapp"], message),
        }


class EvolutionWhatsappProvider:
    """Evolution API v2 WhatsApp provider with 10s timeout and injectable HTTP client."""

    def __init__(
        self,
        *,
        base_url: str = "",
        instance: str = "",
        api_key: str = "",
        timeout_seconds: float = 10.0,
        client_factory: Callable[[], httpx.AsyncClient] | None = None,
    ) -> None:
        self.channel = "evolution_api"
        self.base_url = str(base_url or "").strip().rstrip("/")
        self.instance = str(instance or "").strip()
        self.api_key = str(api_key or "").strip()
        self.timeout_seconds = timeout_seconds
        self._client_factory = client_factory

    def _make_client(self) -> httpx.AsyncClient:
        if self._client_factory is not None:
            return self._client_factory()
        return httpx.AsyncClient(timeout=self.timeout_seconds)

    async def test_connection(self) -> dict[str, Any]:
        if not self.base_url or not self.instance or not self.api_key:
            return {
                "ok": False,
                "state": "unconfigured",
                "message": "Preencha URL base, Instância e API Key para testar.",
            }

        url = f"{self.base_url}/instance/connectionState/{quote(self.instance, safe='')}"
        try:
            async with self._make_client() as http_client:
                res = await http_client.get(url, headers={"apikey": self.api_key})
            try:
                data = res.json()
            except Exception:
                data = {}

            if res.status_code >= 400:
                return {
                    "ok": False,
                    "state": "error",
                    "message": data.get("message") or f"Evolution API retornou HTTP {res.status_code}.",
                }

            state = (data.get("instance") or {}).get("state") or data.get("state") or "unknown"
            connected = state == "open"
            return {
                "ok": connected,
                "state": state,
                "message": (
                    f"Instância conectada ({state})."
                    if connected
                    else f"Instância não conectada (estado: {state})."
                ),
            }
        except Exception as exc:
            return {
                "ok": False,
                "state": "unreachable",
                "message": f"Falha ao conectar na Evolution API: {exc}",
            }

    def _require_configured(self) -> None:
        if not self.base_url or not self.instance or not self.api_key:
            raise AppError("Preencha URL base, Instância e API Key da Evolution API.", 400)

    def _headers(self) -> dict[str, str]:
        return {"Content-Type": "application/json", "apikey": self.api_key}

    async def connect_instance(self) -> dict[str, Any]:
        """Check state, auto-create instance on 404, and return QR Code if disconnected."""
        self._require_configured()
        inst = quote(self.instance, safe="")
        try:
            async with self._make_client() as http_client:
                state_res = await http_client.get(
                    f"{self.base_url}/instance/connectionState/{inst}",
                    headers={"apikey": self.api_key},
                )
                if state_res.status_code == 404:
                    create_res = await http_client.post(
                        f"{self.base_url}/instance/create",
                        headers=self._headers(),
                        json={"instanceName": self.instance, "integration": "WHATSAPP-BAILEYS", "qrcode": True},
                    )
                    create_data = create_res.json() if create_res.content else {}
                    if create_res.status_code >= 400:
                        return {
                            "ok": False,
                            "state": "error",
                            "message": create_data.get("message") or f"Erro ao criar instância (HTTP {create_res.status_code}).",
                        }
                    qr_obj = create_data.get("qrcode") or {}
                    qr_b64 = qr_obj.get("base64") or ""
                    qr_code = qr_obj.get("code") or ""
                    if qr_b64 or qr_code:
                        return {
                            "ok": True,
                            "state": "connecting",
                            "qrcode_base64": qr_b64,
                            "qrcode_code": qr_code,
                            "message": "Instância criada. Escaneie o QR Code no WhatsApp.",
                        }
                elif state_res.status_code < 400:
                    state_data = state_res.json() if state_res.content else {}
                    state = (state_data.get("instance") or {}).get("state") or state_data.get("state") or ""
                    if state == "open":
                        return {
                            "ok": True,
                            "state": "open",
                            "qrcode_base64": "",
                            "qrcode_code": "",
                            "message": "Instância já está conectada (open).",
                        }

                conn_res = await http_client.get(
                    f"{self.base_url}/instance/connect/{inst}",
                    headers={"apikey": self.api_key},
                )
                conn_data = conn_res.json() if conn_res.content else {}
                if conn_res.status_code >= 400:
                    return {
                        "ok": False,
                        "state": "error",
                        "message": conn_data.get("message") or f"Evolution API retornou HTTP {conn_res.status_code}.",
                    }
                qr_b64 = conn_data.get("base64") or (conn_data.get("qrcode") or {}).get("base64") or ""
                qr_code = conn_data.get("code") or (conn_data.get("qrcode") or {}).get("code") or ""

                # Evolution API v2 may return {"count": 0} while Baileys is still booting or reconnecting
                for _ in range(3):
                    if qr_b64 or qr_code:
                        break
                    await asyncio.sleep(1.5)
                    st_res = await http_client.get(
                        f"{self.base_url}/instance/connectionState/{inst}",
                        headers={"apikey": self.api_key},
                    )
                    if st_res.status_code < 400 and st_res.content:
                        st_data = st_res.json()
                        cur_state = (st_data.get("instance") or {}).get("state") or st_data.get("state") or ""
                        if cur_state == "open":
                            return {
                                "ok": True,
                                "state": "open",
                                "qrcode_base64": "",
                                "qrcode_code": "",
                                "message": "Instância já está conectada (open).",
                            }
                    retry_res = await http_client.get(
                        f"{self.base_url}/instance/connect/{inst}",
                        headers={"apikey": self.api_key},
                    )
                    if retry_res.status_code < 400 and retry_res.content:
                        retry_data = retry_res.json()
                        qr_b64 = retry_data.get("base64") or (retry_data.get("qrcode") or {}).get("base64") or ""
                        qr_code = retry_data.get("code") or (retry_data.get("qrcode") or {}).get("code") or ""

                if not qr_b64 and not qr_code:
                    return {
                        "ok": False,
                        "state": "connecting",
                        "qrcode_base64": "",
                        "qrcode_code": "",
                        "message": "A instância está em reconexão sem QR Code disponível. Clique em 'Testar Conexão' ou em 'Desconectar' para gerar um novo QR Code.",
                    }

                return {
                    "ok": True,
                    "state": "connecting",
                    "qrcode_base64": qr_b64,
                    "qrcode_code": qr_code,
                    "message": "Escaneie o QR Code no WhatsApp.",
                }
        except Exception as exc:
            return {"ok": False, "state": "unreachable", "message": f"Falha ao conectar na Evolution API: {exc}"}

    async def logout_instance(self) -> dict[str, Any]:
        """Disconnect the WhatsApp session for this instance."""
        self._require_configured()
        inst = quote(self.instance, safe="")
        try:
            async with self._make_client() as http_client:
                res = await http_client.delete(
                    f"{self.base_url}/instance/logout/{inst}",
                    headers={"apikey": self.api_key},
                )
            data = res.json() if res.content else {}
            if res.status_code >= 400:
                return {
                    "ok": False,
                    "state": "error",
                    "message": data.get("message") or f"Erro ao desconectar (HTTP {res.status_code}).",
                }
            return {"ok": True, "state": "close", "message": "Instância desconectada."}
        except Exception as exc:
            return {"ok": False, "state": "unreachable", "message": f"Falha ao desconectar: {exc}"}

    async def set_webhook(self, *, webhook_url: str, webhook_secret: str = "") -> dict[str, Any]:
        """Configure MESSAGES_UPSERT webhook on Evolution API v2."""
        self._require_configured()
        clean_url = str(webhook_url or "").strip()
        if not clean_url:
            raise AppError("Informe a URL de callback do webhook.", 400)
        if webhook_secret and "secret=" not in clean_url:
            sep = "&" if "?" in clean_url else "?"
            clean_url = f"{clean_url}{sep}secret={quote(webhook_secret, safe='')}"

        inst = quote(self.instance, safe="")
        payload = {
            "webhook": {
                "enabled": True,
                "url": clean_url,
                "webhookByEvents": False,
                "webhookBase64": False,
                "events": ["MESSAGES_UPSERT"],
            }
        }
        try:
            async with self._make_client() as http_client:
                res = await http_client.post(
                    f"{self.base_url}/webhook/set/{inst}",
                    headers=self._headers(),
                    json=payload,
                )
            data = res.json() if res.content else {}
            if res.status_code >= 400:
                return {
                    "ok": False,
                    "webhook_url": clean_url,
                    "message": data.get("message") or f"Erro ao configurar webhook (HTTP {res.status_code}).",
                }
            return {"ok": True, "webhook_url": clean_url, "message": "Webhook ativado na Evolution API!"}
        except Exception as exc:
            return {"ok": False, "webhook_url": clean_url, "message": f"Falha ao configurar webhook: {exc}"}

    async def send(self, *, client: dict[str, Any], message: str, category: str = "") -> dict[str, Any]:
        digits = re.sub(r"\D", "", str(client.get("whatsapp") or ""))
        if not digits:
            return {
                "ok": False,
                "channel": self.channel,
                "error": "Cliente sem WhatsApp cadastrado.",
            }
        url = f"{self.base_url}/message/sendText/{quote(self.instance, safe='')}"
        try:
            async with self._make_client() as http_client:
                res = await http_client.post(
                    url,
                    headers={"Content-Type": "application/json", "apikey": self.api_key},
                    json={"number": client["whatsapp"], "text": message},
                )
            if res.status_code >= 400:
                try:
                    err_data = res.json()
                except Exception:
                    err_data = {}
                raw_msg = err_data.get("message")
                if not raw_msg and isinstance(err_data.get("response"), dict):
                    raw_msg = err_data["response"].get("message")
                if isinstance(raw_msg, list):
                    detail = "; ".join(_format_evolution_error_item(item) for item in raw_msg)
                elif isinstance(raw_msg, dict):
                    detail = _format_evolution_error_item(raw_msg)
                elif raw_msg:
                    detail = str(raw_msg)
                else:
                    detail = ""
                return {
                    "ok": False,
                    "channel": self.channel,
                    "error": detail or f"Evolution API HTTP {res.status_code}",
                }
            return {
                "ok": True,
                "channel": self.channel,
                "link": build_whatsapp_link(client["whatsapp"], message),
            }
        except Exception as exc:
            return {
                "ok": False,
                "channel": self.channel,
                "error": f"Erro Evolution API: {exc}",
            }


def resolve_active_provider(
    db: sqlite3.Connection,
    client_factory: Callable[[], httpx.AsyncClient] | None = None,
) -> LocalWhatsappProvider | EvolutionWhatsappProvider:
    """Resolve active WhatsApp provider from settings, falling back to LocalWhatsappProvider."""
    cfg = get_raw_settings(db)
    if (
        cfg["provider_mode"] == "evolution"
        and cfg["evolution_url"]
        and cfg["evolution_instance"]
        and cfg["evolution_api_key"]
    ):
        return EvolutionWhatsappProvider(
            base_url=cfg["evolution_url"],
            instance=cfg["evolution_instance"],
            api_key=cfg["evolution_api_key"],
            client_factory=client_factory,
        )
    return LocalWhatsappProvider()
