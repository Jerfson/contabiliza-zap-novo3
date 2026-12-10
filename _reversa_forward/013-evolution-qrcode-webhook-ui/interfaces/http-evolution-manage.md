# Contrato HTTP: Gestão Evolution API via Configurações

> Identificador: `013-evolution-qrcode-webhook-ui`
> Data: `2026-11-27`
> Roteador: `app/routers/settings.py` (autenticado via `require_session`)

## 1. `POST /api/settings/evolution/connect`

Verifica estado da instância, cria automaticamente se `404`, e retorna QR Code (`base64`/`code`) ou status `open`.

### Response `200 OK`
```json
{
  "ok": true,
  "state": "connecting",
  "qrcode_base64": "data:image/png;base64,...",
  "qrcode_code": "...",
  "message": "Escaneie o QR Code no WhatsApp."
}
```

## 2. `POST /api/settings/evolution/logout`

Desconecta a instância na Evolution API.

### Response `200 OK`
```json
{ "ok": true, "state": "close", "message": "Instância desconectada." }
```

## 3. `POST /api/settings/evolution/webhook`

Configura o webhook `MESSAGES_UPSERT` na Evolution API apontando para `webhook_url` (anexando `?secret=` quando `evolution_webhook_secret` estiver configurado).

### Request Body
```json
{
  "webhook_url": "http://host.docker.internal:3000/api/webhooks/evolution"
}
```

### Response `200 OK`
```json
{
  "ok": true,
  "webhook_url": "http://host.docker.internal:3000/api/webhooks/evolution",
  "message": "Webhook ativado na Evolution API."
}
```
