# Contrato HTTP: `GET /api/dispatch/adhoc/status`

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`

## Request

- Método: `GET`
- Caminho: `/api/dispatch/adhoc/status`
- Autenticação: Sessão obrigatória (`require_session`)

## Response (`200 OK`)

```json
{
  "job_id": "uuid",
  "status": "idle | running | completed | cancelled | failed",
  "phase": "idle | sending | waiting_next_message | pausing_between_blocks | done",
  "total": 60,
  "processed": 20,
  "sent": 20,
  "failed": 0,
  "delay_remaining_seconds": 298,
  "cancel_requested": false,
  "error": "",
  "logs": [],
  "started_at": "2026-12-10T13:40:00Z",
  "finished_at": null
}
```

## Delta sobre o contrato anterior

- Adicionado o campo `delay_remaining_seconds` (`int >= 0`), indicando os segundos restantes na fase `waiting_next_message` (`20–60s`) ou `pausing_between_blocks` (`300s`). Em qualquer outra fase, retorna `0`.
