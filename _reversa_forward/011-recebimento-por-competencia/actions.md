# Actions: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`
> Roadmap: `_reversa_forward/011-recebimento-por-competencia/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 9 |
| Paralelizáveis (`[//]`) | 6 |
| Maior cadeia de dependência | 4 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Criar tabela `client_receipts` (`PRIMARY KEY (client_id, competence)`) em `app/core/db.py` | - | `[//]` | `app/core/db.py` | 🟢 | `[X]` |
| T002 | Criar schema `ReceiptMarkRequest` em `app/schemas/receipts.py` | - | `[//]` | `app/schemas/receipts.py` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Implementar `validate_competence`, `list_receipts`, `mark_received`, `unmark_received` e `get_received_client_ids` em `app/services/receipts.py` | T001 | `[//]` | `app/services/receipts.py` | 🟢 | `[X]` |
| T004 | Atualizar `process_rules_for_date` em `app/services/dispatcher.py` para pular clientes marcados como recebidos na competência | T003 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T005 | Criar testes em `tests_py/test_receipts.py` cobrindo listagem, marcação, reversão, skip em regras, envio normal em avulso e erros `400`/`404` | T004 | `[//]` | `tests_py/test_receipts.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T006 | Criar roteador `app/routers/receipts.py` com `GET /api/receipts`, `PUT /api/receipts/{client_id}` e `DELETE /api/receipts/{client_id}` | T002, T003 | `[//]` | `app/routers/receipts.py` | 🟢 | `[X]` |
| T007 | Registrar `receipts.router` em `app/main.py` | T006 | - | `app/main.py` | 🟢 | `[X]` |
| T008 | Adicionar botão de navegação e painel **Recebimentos** em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T009 | Implementar lógica da aba **Recebimentos** (filtros, contadores, baixa e reversão) em `public/app.js` | T007, T008 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 9 ações concluídas com sucesso; `pytest -p no:cacheprovider -v` passou 16/16 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-27 | Todas as 9 ações concluídas por `/reversa-coding` | reversa |
