# Interface Contract: Rules API (`/api/rules`)

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`

## 1. `POST /api/rules` (autenticado via `require_session`)

### Request Body (`RuleCreate`)

```json
{
  "name": "Extrato Maquininha dia 27",
  "template_id": 1,
  "day_of_month": 27,
  "send_time": "18:08",
  "target_tag": "maquininha",
  "category": "maquininha"
}
```

- `send_time`: opcional na API (padrão `"00:00"` quando omitido ou vazio); quando informado, deve seguir `^([01]\d|2[0-3]):[0-5]\d$`.

### Responses

- `201 Created`: objeto da regra criada incluindo `"send_time": "18:08"`.
- `400 Bad Request`: `{"error": "Horário inválido. Use o formato HH:MM (00:00 a 23:59)."}` quando `send_time` não casa com o padrão.
- `404 Not Found`: template não encontrado.

## 2. `GET /api/rules` (autenticado via `require_session`)

- `200 OK`: lista de regras ordenada por `day_of_month ASC, send_time ASC, id ASC`, cada item contendo `send_time`.
