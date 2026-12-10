# Contrato HTTP: Lote de Aviso Avulso e Configurações de Cadência

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`

## 1. `POST /api/dispatch/adhoc/start`

- **Auth:** Sessão autenticada (`require_session`).
- **Request:** Mesmo schema de `AdHocDispatchRequest` (`template_id`, `custom_body`, `category`, `tag`, `client_ids`, `competence`, `vencimento`).
- **Response `200`:**
  ```json
  {
    "job_id": "uuid",
    "status": "running",
    "phase": "sending",
    "total": 60,
    "processed": 0,
    "sent": 0,
    "failed": 0,
    "logs": []
  }
  ```
- **Erros:**
  - `400`: Sem corpo/template válido ou nenhum cliente ativo encontrado.
  - `409`: Já existe um lote avulso em execução (`status == "running"`).

## 2. `GET /api/dispatch/adhoc/status`

- **Auth:** Sessão autenticada (`require_session`).
- **Response `200`:** Snapshot do lote atual (ou `{"status": "idle", "total": 0, "processed": 0, "sent": 0, "failed": 0, "logs": []}` se nenhum lote tiver sido executado).

## 3. `POST /api/dispatch/adhoc/cancel`

- **Auth:** Sessão autenticada (`require_session`).
- **Response `200`:** Snapshot atualizado com `cancel_requested: true` (e `status: "cancelled"` assim que o envio em curso concluir).
- **Erros:** `400` se não houver lote em execução.

## 4. `GET /api/settings` e `PUT /api/settings`

- Novos campos aceitos e retornados:
  - `adhoc_batch_size` (`int`, `1..500`, padrão `20`)
  - `adhoc_block_pause_min_seconds` (`int`, `0..3600`, padrão `120`)
  - `adhoc_block_pause_max_seconds` (`int`, `min..3600`, padrão `180`)
