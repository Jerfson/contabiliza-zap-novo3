# Actions: Disparo Automático de Alertas de Certificado A1

> Identificador: `009-auto-alertas-certificado-a1`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/009-auto-alertas-certificado-a1/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 7 |
| Paralelizáveis (`[//]`) | 5 |
| Maior cadeia de dependência | 4 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Criar tabela `cert_alert_dispatches` com `PRIMARY KEY (client_id, cert_valid_until, milestone)` em `src/db.js` | - | `[//]` | `src/db.js` | 🟢 | `[X]` |
| T002 | Estender `src/services/settings.js` com `cert_auto_enabled` e `cert_auto_milestones` (padrão `[30, 15, 7, 0]` e validação) | - | `[//]` | `src/services/settings.js` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Implementar `processCertificateAlerts` em `src/services/dispatcher.js` com idempotência por certificado/marco, marco `expired` e envio multicanal | T001, T002 | - | `src/services/dispatcher.js` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Adicionar testes em `tests/cert-alerts.test.js` cobrindo marcos configuráveis, `expired`, idempotência e renovação de `cert_valid_until` | T003 | `[//]` | `tests/cert-alerts.test.js` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T005 | Adicionar `POST /api/dispatch/run-cert-alerts` e chamar `processCertificateAlerts` no agendador horário em `src/server.js` | T003 | `[//]` | `src/server.js` | 🟢 | `[X]` |
| T006 | Adicionar card **Alertas Automáticos de Certificado A1** na aba Automações em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T007 | Carregar/salvar configuração de alertas A1 e ligar o botão **Executar Alertas A1 Agora** em `public/app.js` | T005, T006 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 7 ações concluídas com sucesso; `npm test` passou 22/22 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 7 ações concluídas por `/reversa-coding` | reversa |
