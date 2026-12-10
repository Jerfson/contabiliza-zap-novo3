# Data Delta: Envio em Lote no Aviso Avulso

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`

## Alterações de Schema (DDL)

- Nenhuma tabela criada, alterada ou removida.

## Novas chaves em `app_settings`

| Chave | Tipo lógico | Padrão | Validação | Descrição |
|---|---|---|---|---|
| `adhoc_batch_size` | inteiro (`str` no SQLite) | `"20"` | `1` a `500` | Quantidade de mensagens enviadas antes de aplicar a pausa estendida entre blocos |
| `adhoc_block_pause_min_seconds` | inteiro (`str` no SQLite) | `"120"` | `0` a `3600` | Duração mínima (em segundos) da pausa estendida entre blocos |
| `adhoc_block_pause_max_seconds` | inteiro (`str` no SQLite) | `"180"` | `>= min` e `<= 3600` | Duração máxima (em segundos) da pausa estendida entre blocos |

## Estado em memória (`app.state`)

- Objeto de controle do lote avulso ativo/recente:
  - `job_id: str`
  - `status: "idle" | "running" | "completed" | "cancelled" | "failed"`
  - `phase: "idle" | "sending" | "waiting_next_message" | "pausing_between_blocks" | "done"`
  - `total: int`, `processed: int`, `sent: int`, `failed: int`
  - `block_size: int`, `current_block: int`, `total_blocks: int`
  - `pause_remaining_seconds: float`
  - `logs: list[dict]`
  - `error: str`
  - `started_at: str`, `finished_at: str | None`
