# Actions: Painel e Lembrete de Certificados A1 a Vencer

> Identificador: `004-alertas-certificado-a1`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/004-alertas-certificado-a1/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 6 |
| Paralelizáveis (`[//]`) | 2 |
| Maior cadeia de dependência | 4 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Adicionar seed idempotente `ensureRenewalTemplate(db)` em `src/db.js` para garantir template "Renovação de Certificado A1" | - | `[//]` | `src/db.js` | 🟡 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T002 | Estender `getDashboardStats` com `certAlerts` (`vencido`, `critico`, `atencao`) e criar `sendCertificateRenewalReminder` em `src/services/dispatcher.js` | T001 | - | `src/services/dispatcher.js` | 🟡 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Criar `tests/cert-alerts.test.js` testando ordenação por urgência, filtro `15/30/60` dias e disparo de renovação | T002 | `[//]` | `tests/cert-alerts.test.js` | 🟡 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Atualizar `GET /api/dashboard` (query `days`) e adicionar `POST /api/dispatch/cert-renewal` em `src/server.js` | T002 | - | `src/server.js` | 🟡 | `[X]` |
| T005 | Adicionar card e seção "Certificados A1 em Alerta" com seletor `15/30/60 dias` e botão "Avisar Todos" em `public/index.html` | T004 | - | `public/index.html` | 🟡 | `[X]` |
| T006 | Integrar renderização de alertas, badges de urgência e ações de disparo individual/lote em `public/app.js` | T005 | - | `public/app.js` | 🟡 | `[X]` |

## Notas de execução

- `tests/core.test.js` atualizado para refletir os 4 templates padrão (3 iniciais + Renovação de Certificado A1).
- `npm test` executado com 13/13 testes passando.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 6 ações concluídas por `/reversa-coding` | reversa |
