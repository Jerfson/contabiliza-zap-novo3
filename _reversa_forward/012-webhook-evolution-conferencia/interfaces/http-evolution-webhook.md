# Contrato HTTP: Webhook Evolution API e Rejeição de Conferência

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`

## 1. `POST /api/webhooks/evolution`

Rota pública autenticada por segredo (`evolution_webhook_secret` quando configurado).

### Autenticação
- Aceita `?secret=<token>` na query string ou header `x-webhook-secret` / `apikey`.
- Se `evolution_webhook_secret` estiver vazio nas configurações, aceita sem token; se preenchido e não conferir (`hmac.compare_digest`), retorna `401`.

### Response `200 OK`
```json
{
  "ok": true,
  "processed": 1,
  "ignored": 0,
  "updated_clients": [1]
}
```

---

## 2. `POST /api/receipts/{client_id}/reject`

Rota autenticada (`require_session`) para rejeitar um item em conferência.

### Request Body
```json
{ "competence": "2026-11", "notify": true }
```

### Response `200 OK`
```json
{
  "ok": true,
  "client_id": 1,
  "competence": "2026-11",
  "status": "pending",
  "notified": true
}
```
