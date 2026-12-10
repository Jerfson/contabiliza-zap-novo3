# Contrato HTTP: Reenvio de Logs com Falha

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`
> Roteador: `app/routers/dispatch.py` (autenticado via `require_session`)

## 1. `POST /api/logs/{log_id}/retry`

Reenvia um único registro de disparo com `status = 'falhou'`.

### Request
- **Path param:** `log_id` (`int`) — ID do registro em `dispatch_logs`.
- **Body:** vazio.

### Response `200 OK`
```json
{
  "ok": true,
  "id": 42,
  "status": "enviado",
  "channel": "evolution_api",
  "retry_count": 1,
  "error_message": "",
  "sent_at": "2026-11-27T13:55:00Z",
  "wa_link": ""
}
```

### Erros
- `401`: sessão ausente ou expirada.
- `404`: registro `log_id` não encontrado.
- `400`: registro não está com `status = 'falhou'`, cliente está inativo (`active = 0`) ou não possui contato válido para o canal.

---

## 2. `POST /api/logs/retry-failed`

Reenvia em lote todos os registros com `status = 'falhou'` que correspondem aos filtros informados.

### Request Body (opcional, JSON)
```json
{
  "client_id": 10,
  "category": "maquininha",
  "competence": "2026-11",
  "from": "2026-11-01",
  "to": "2026-11-30"
}
```
Todos os campos são opcionais; quando omitidos, considera todos os logs com `status = 'falhou'` (respeitando limite seguro de lote, ex. até `200` por chamada).

### Response `200 OK`
```json
{
  "processed": 2,
  "sent": 2,
  "failed": 0,
  "items": [
    { "id": 42, "status": "enviado", "retry_count": 1, "error_message": "" },
    { "id": 43, "status": "enviado", "retry_count": 1, "error_message": "" }
  ]
}
```

### Idempotência e Timeout
- Apenas registros com `status = 'falhou'` são selecionados; registros já marcados como `enviado` nunca são reprocessados.
- Cada chamada ao provedor externo respeita o timeout de `10s`.
