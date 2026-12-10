# Roadmap: Filtros Completos no Histórico de Envios

> Identificador: `007-filtros-historico`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/007-filtros-historico/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Refatorar `listLogs` em `src/services/dispatcher.js` para construir cláusulas `WHERE` parametrizadas em SQLite antes do `LIMIT`, adicionando suporte a `competence` (`YYYY-MM`), `from` (`YYYY-MM-DD`) e `to` (`YYYY-MM-DD`), além de `clientId`, `category` e `status`. Expor os novos query params em `GET /api/logs` (`src/server.js`) e adicionar na aba **Histórico** (`public/index.html`, `public/app.js`) os controles de **Cliente**, **Competência**, **Período (De / Até)** e botão **Limpar filtros**.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Segurança com prepared statements (`_reversa_sdd/sdd/client-management.md#7`) | Cláusulas `WHERE` montadas com placeholders `?` e parâmetros vinculados, sem interpolação de entrada do usuário | respeita |
| Portabilidade local (`_reversa_sdd/prd.md#6`) | Usa apenas SQLite nativo e controles HTML padrão (`<select>`, `<input type="month">`, `<input type="date">`) | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Aplicar todos os filtros no `WHERE` SQL antes de `LIMIT ?` | Corrige o corte prematuro de registros antigos quando existem >100 envios no histórico | Aumentar `LIMIT` e filtrar em memória (não escala e continua falhando acima do novo limite) | 🟢 |
| D-02 | Comparar `from`/`to` via `sent_at >= '${from}T00:00:00.000Z'` (parametrizado) e `sent_at <= '${to}T23:59:59.999Z'` | `sent_at` é gravado em ISO 8601 UTC ordenado lexicograficamente, permitindo comparação direta e indexável | Converter strings em JS para cada linha | 🟡 |
| D-03 | Popular `<select id="filter-log-client">` a partir de `/api/clients` ao abrir a aba Histórico | Garante lista atualizada ordenada por nome mesmo após novos cadastros | Campo de texto livre por ID numérico (má usabilidade) | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `reminder-dispatcher` (`src/services/dispatcher.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `regra-alterada` | `listLogs` passa a filtrar em SQL com `WHERE` parametrizado e aceita `competence`, `from`, `to` |
| `http-server` (`src/server.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `contrato-alterado` | `GET /api/logs` repassa `competence`, `from` e `to` para `listLogs` |
| `web-ui` (`public/index.html`, `public/app.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `regra-alterada` | Aba Histórico ganha seletor de Cliente, Competência, Período (`De`/`Até`) e botão Limpar filtros |

## 6. Delta no modelo de dados

- Resumo das mudanças: nenhuma alteração de schema; apenas consulta filtrada sobre `dispatch_logs`.
- Detalhe completo em: `_reversa_forward/007-filtros-historico/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| Listagem filtrada de logs (`GET /api/logs`) | HTTP | `_reversa_forward/007-filtros-historico/interfaces/logs-api.md` |

## 8. Plano de migração

n/a (não altera schema nem dados existentes).

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Fuso horário entre data local e `sent_at` UTC próximo à meia-noite | baixo | média | Documentar filtro inclusivo sobre `sent_at` ISO e manter competência `YYYY-MM` como filtro principal mensal |
| Perda da seleção atual do dropdown de clientes ao recarregar a aba | baixo | média | Preservar o `value` selecionado ao repopular `#filter-log-client` |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes em `tests/core.test.js` cobrindo filtros em SQL com >100 logs, competência e período
- [ ] `npm test` passando integralmente
- [ ] `regression-watch.md` gerado

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
