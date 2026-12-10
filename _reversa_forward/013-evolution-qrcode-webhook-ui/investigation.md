# Investigation: Conexão QR Code e Webhook 1-Clique da Evolution API

> Identificador: `013-evolution-qrcode-webhook-ui`
> Data: `2026-11-27`

## 1. Endpoints da Evolution API v2 utilizados

- `GET /instance/connectionState/{instance}`: verifica estado (`open`, `connecting`, `close`). Retorna `404` se a instância não existir.
- `POST /instance/create`: cria instância com `{"instanceName": instance, "integration": "WHATSAPP-BAILEYS", "qrcode": true}` e já pode retornar `qrcode.base64` na resposta.
- `GET /instance/connect/{instance}`: gera/retorna `{"base64": "data:image/png;base64,...", "code": "..."}`.
- `DELETE /instance/logout/{instance}`: desconecta a sessão WhatsApp da instância.
- `POST /webhook/set/{instance}`: configura webhook na Evolution API v2 com `{"webhook": {"enabled": true, "url": url, "webhookByEvents": false, "webhookBase64": false, "events": ["MESSAGES_UPSERT"]}}`.
