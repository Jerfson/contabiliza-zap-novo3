# Actions: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`
> Roadmap: `_reversa_forward/010-reenvio-retry-falhas/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 9 |
| Paralelizáveis (`[//]`) | 6 |
| Maior cadeia de dependência | 4 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Adicionar migração idempotente `ensure_dispatch_retry_columns` (`retry_count`) e índice `idx_dispatch_retry` em `app/core/db.py` | - | `[//]` | `app/core/db.py` | 🟢 | `[X]` |
| T002 | Adicionar schema `RetryFailedRequest` em `app/schemas/dispatch.py` | - | `[//]` | `app/schemas/dispatch.py` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Implementar `retry_dispatch_log`, `retry_failed_logs` e retorno de `retry_count` em `list_logs` em `app/services/dispatcher.py` | T001 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |
| T004 | Implementar `process_failed_retries` (`retry_count < 3`) em `app/services/dispatcher.py` | T003 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T005 | Criar testes em `tests_py/test_retry.py` cobrindo retry individual, lote filtrado, agendador (`retry_count < 3`) e casos negativos | T004 | `[//]` | `tests_py/test_retry.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T006 | Expor `POST /api/logs/{log_id}/retry` e `POST /api/logs/retry-failed` em `app/routers/dispatch.py` | T002, T003 | `[//]` | `app/routers/dispatch.py` | 🟢 | `[X]` |
| T007 | Chamar `process_failed_retries` no `_scheduler_loop` em `app/main.py` | T004 | `[//]` | `app/main.py` | 🟢 | `[X]` |
| T008 | Adicionar botão **Reenviar falhas** na barra da aba Histórico em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T009 | Exibir `retry_count` e ligar ações **Reenviar** individual e **Reenviar falhas** em lote em `public/app.js` | T006, T008 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 9 ações concluídas com sucesso; `pytest -p no:cacheprovider -v` passou 13/13 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-27 | Todas as 9 ações concluídas por `/reversa-coding` | reversa |
