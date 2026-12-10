# Actions: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`
> Roadmap: `_reversa_forward/012-webhook-evolution-conferencia/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 10 |
| Paralelizáveis (`[//]`) | 7 |
| Maior cadeia de dependência | 5 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Adicionar migração idempotente `ensure_receipt_status_column` (`status`) em `app/core/db.py` | - | `[//]` | `app/core/db.py` | 🟢 | `[X]` |
| T002 | Adicionar `evolution_webhook_secret` em `SettingsUpdate` em `app/schemas/settings.py` | - | `[//]` | `app/schemas/settings.py` | 🟢 | `[X]` |
| T003 | Adicionar schema `ReceiptRejectRequest` em `app/schemas/receipts.py` | - | `[//]` | `app/schemas/receipts.py` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Estender `app/services/settings.py` com `evolution_webhook_secret` (mascaramento e preservação) | T002 | `[//]` | `app/services/settings.py` | 🟢 | `[X]` |
| T005 | Estender `app/services/receipts.py` com `in_review`, contador, `mark_in_review_from_webhook` e `reject_receipt(..., notify)` | T001 | `[//]` | `app/services/receipts.py` | 🟢 | `[X]` |
| T006 | Criar `app/services/webhook.py` para validar token, filtrar anexos `messages.upsert` e acionar `mark_in_review_from_webhook` | T004, T005 | - | `app/services/webhook.py` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T007 | Criar testes em `tests_py/test_webhook_review.py` cobrindo webhook, filtro de anexos, segurança por token, aprovação e rejeição com/sem aviso | T006 | `[//]` | `tests_py/test_webhook_review.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T008 | Criar `app/routers/webhooks.py`, expor `POST /api/receipts/{client_id}/reject` em `app/routers/receipts.py` e registrar em `app/main.py` | T003, T005, T006 | - | `app/routers/webhooks.py` | 🟢 | `[X]` |
| T009 | Adicionar opção `Em conferência` em Recebimentos e campo `evolution_webhook_secret` em Configurações em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T010 | Atualizar `public/app.js` com badge/ações de conferência (**Aprovar**, **Rejeitar**, **Rejeitar e avisar**) e campo do webhook | T008, T009 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 10 ações concluídas com sucesso e suíte validada com `pytest -p no:cacheprovider -v`.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-27 | Todas as 10 ações concluídas por `/reversa-coding` | reversa |
