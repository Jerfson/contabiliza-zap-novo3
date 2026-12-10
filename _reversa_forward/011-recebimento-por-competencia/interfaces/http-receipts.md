# Contrato HTTP: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`
> Roteador: `app/routers/receipts.py` (autenticado via `require_session`)

## 1. `GET /api/receipts`

Lista os clientes ativos para a competência informada, com status de recebimento e contadores.

### Query Params
- `competence` (`str`, opcional, padrão mês atual `YYYY-MM`)
- `status` (`str`, opcional: `all` | `received` | `pending`, padrão `all`)
- `tag` (`str`, opcional)
- `q` (`str`, opcional — busca por nome, empresa ou WhatsApp)

### Response `200 OK`
```json
{
  "competence": "2026-11",
  "summary": { "total": 10, "received": 4, "pending": 6 },
  "items": [
    {
      "client_id": 1,
      "name": "Ana",
      "company": "Alpha",
      "whatsapp": "5511999990001",
      "tags": ["maquininha"],
      "status": "received",
      "notes": "Enviou extrato",
      "received_at": "2026-11-27T14:00:00Z"
    }
  ]
}
```

### Erros
- `400`: `competence` em formato inválido (diferente de `YYYY-MM`).
- `401`: sessão ausente ou expirada.

---

## 2. `PUT /api/receipts/{client_id}`

Marca um cliente como recebido na competência (idempotente).

### Request Body
```json
{ "competence": "2026-11", "notes": "Extrato enviado por e-mail" }
```

### Response `200 OK`
Retorna o registro atualizado (`client_id`, `competence`, `status: "received"`, `notes`, `received_at`).

### Erros
- `400`: `competence` inválida.
- `404`: cliente não encontrado.

---

## 3. `DELETE /api/receipts/{client_id}?competence=YYYY-MM`

Remove a marcação de recebido do cliente na competência, revertendo para `pending`.

### Response `200 OK`
```json
{ "ok": true, "client_id": 1, "competence": "2026-11", "status": "pending" }
```

### Erros
- `400`: `competence` inválida ou ausente.
- `404`: cliente não encontrado.
