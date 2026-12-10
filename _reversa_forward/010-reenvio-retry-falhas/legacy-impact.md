# Legacy Impact: Reenvio e Retry de Falhas no Histórico

> Data: `2026-11-27`
> Identificador: `010-reenvio-retry-falhas`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Resumo de arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/core/db.py` | `db` | `delta-de-dados` | MEDIUM | Adiciona coluna `retry_count` e índice `idx_dispatch_retry` em `dispatch_logs` via migração idempotente |
| `app/schemas/dispatch.py` | `server` | `delta-de-contrato-externo` | LOW | Adiciona `RetryFailedRequest` para filtros do reenvio em lote |
| `app/services/dispatcher.py` | `dispatcher` | `regra-nova` | MEDIUM | Extrai `_build_log_where` e implementa `retry_dispatch_log`, `retry_failed_logs` e `process_failed_retries` |
| `app/routers/dispatch.py` | `server` | `delta-de-contrato-externo` | MEDIUM | Expõe `POST /api/logs/{log_id}/retry` e `POST /api/logs/retry-failed` sob `require_session` |
| `app/main.py` | `server` | `regra-nova` | MEDIUM | Acopla `process_failed_retries` ao `_scheduler_loop` horário |
| `public/index.html` | `frontend` | `regra-nova` | LOW | Adiciona botão **Reenviar falhas** na barra de filtros da aba Histórico |
| `public/app.js` | `frontend` | `regra-nova` | LOW | Exibe `(Nx)` de tentativas, botão **Reenviar** por linha com falha e ação de reenvio em lote |
| `tests_py/test_retry.py` | `dispatcher` | `componente-novo` | LOW | Adiciona 3 testes cobrindo retry individual, lote filtrado, agendador e casos negativos |

## Diff conceitual por componente

- **Persistência (`db`):** `dispatch_logs` ganha `retry_count INTEGER NOT NULL DEFAULT 0` e índice `(status, retry_count)` sem alterar colunas existentes.
- **Disparador (`dispatcher`):** reenvios reutilizam `rendered_message` e `channel` do log original, atualizando o registro in-place e incrementando `retry_count`. O agendador horário reprocessa apenas `status = 'falhou'` com `retry_count < 3` e cliente ativo.
- **API e UI (`server` / `frontend`):** novas rotas autenticadas permitem reenvio pontual ou em lote filtrado diretamente da aba Histórico de Envios.

## Preservadas

- Regra 2 (`_reversa_sdd/domain.md`): clientes inativos (`active = 0`) não são excluídos fisicamente e não recebem novos envios.
- Regra 5 (`_reversa_sdd/domain.md`): idempotência de regras automáticas continua checando `status = 'enviado'` por `(rule_id, client_id, competence)`.
- Regra 10 (`_reversa_sdd/domain.md`): todas as rotas administrativas permanecem protegidas por sessão autenticada.

## Modificadas

- Lacuna `GAP-01` (`_reversa_sdd/gaps.md`): ausência de fila de retry para `status = 'falhou'` passa a ser atendida por reenvio manual (individual e em lote) e retentativa automática horária com limite `retry_count < 3`.
