# Roadmap: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`
> Requirements: `_reversa_forward/011-recebimento-por-competencia/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

A feature adiciona uma tabela `client_receipts` em SQLite (`PRIMARY KEY (client_id, competence)`) para registrar a entrega de documentos por cliente e competência (`YYYY-MM`). Um novo serviço `app/services/receipts.py` centraliza a validação de competência, listagem com junção única sobre `clients`, marcação (`mark_received`) e reversão (`unmark_received`). O motor de regras `process_rules_for_date` em `app/services/dispatcher.py` consulta os clientes recebidos da competência e os pula (`skipped += 1`), mantendo `send_adhoc` inalterado. Na camada HTTP, um roteador dedicado `app/routers/receipts.py` expõe os endpoints autenticados sob `/api/receipts` e a interface web ganha uma aba **Recebimentos** com seletor de competência, filtros, contadores e botão de baixa rápida.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Simplicidade e autocontenção (`_reversa_sdd/prd.md#6-restricoes`) | Nova tabela no SQLite local e aba leve na SPA existente, sem dependências externas | respeita |
| Não-destrutividade e idempotência (`_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas`) | `INSERT ... ON CONFLICT DO UPDATE` garante idempotência ao marcar recebimento; exclusão apenas remove a baixa da competência | respeita |
| Segurança de acesso único (`_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas`) | Rotas em `app/routers/receipts.py` protegidas por `Depends(require_session)` | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Criar tabela dedicada `client_receipts` com `PRIMARY KEY (client_id, competence)` | Garante unicidade nativa por `(cliente, competência)` e evita alterar a tabela `clients` | Coluna JSON em `clients`; tabela por categoria | 🟢 |
| D-02 | Carregar o conjunto `received_client_ids` da competência no início de `process_rules_for_date` | Evita uma query SQL extra por cliente dentro do loop de regras | Query individual dentro do loop | 🟢 |
| D-03 | Criar `app/services/receipts.py`, `app/schemas/receipts.py` e `app/routers/receipts.py` | Mantém coesão modular alinhada com `clients`, `templates` e `dispatch` | Colocar tudo em `clients.py` ou `dispatcher.py` | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente: todas as `[DÚVIDA]` foram resolvidas na sessão de `/reversa-clarify` em `2026-11-27`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `db` | `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido` | delta-de-dados | Criação da tabela `client_receipts` em `app/core/db.py` |
| `receipts` | `_reversa_sdd/architecture.md#visao-geral-arquitetural` | componente-novo | Novo serviço `app/services/receipts.py`, schema `app/schemas/receipts.py` e roteador `app/routers/receipts.py` |
| `dispatcher` | `_reversa_sdd/code-analysis.md#8-dispatcher-srcservicesdispatcherjs` | regra-alterada | `process_rules_for_date` pula clientes já marcados em `client_receipts` na competência |
| `server` | `_reversa_sdd/code-analysis.md#1-server-srcserverjs` | contrato-novo | Registra `receipts.router` em `app/main.py` |
| `frontend` | `_reversa_sdd/code-analysis.md#12-frontend-public` | componente-novo | Nova aba **Recebimentos** em `public/index.html` e `public/app.js` |

## 6. Delta no modelo de dados

- Resumo das mudanças: criação da tabela `client_receipts` com chave primária composta `(client_id, competence)`, `notes` e `received_at`.
- Detalhe completo em: `_reversa_forward/011-recebimento-por-competencia/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| API HTTP de Recebimentos | HTTP | `_reversa_forward/011-recebimento-por-competencia/interfaces/http-receipts.md` |

## 8. Plano de migração

1. Adicionar `CREATE TABLE IF NOT EXISTS client_receipts (...)` dentro de `open_database()` em `app/core/db.py`.
2. Como é uma tabela nova, bases existentes são atualizadas automaticamente na próxima inicialização sem perda de dados.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Competência enviada em formato inválido (ex.: `11/2026`) | baixo | média | Validação estrita `^\d{4}-(0[1-9]|1[0-2])$` retornando `AppError(..., 400)` |
| Exclusão física de cliente apagar histórico de recebimento | baixo | baixa | `ON DELETE CASCADE` acompanha a regra de exclusão física (clientes com `dispatch_logs` já são apenas inativados) |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Suíte `pytest -p no:cacheprovider -v` passando 100% com testes novos cobrindo CRUD de recebimentos, filtros, skip em `process_rules_for_date`, envio normal em `send_adhoc` e validação de erros

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-plan` | reversa |
