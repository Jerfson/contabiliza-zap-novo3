# Roadmap: Painel e Lembrete de Certificados A1 a Vencer

> Identificador: `004-alertas-certificado-a1`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/004-alertas-certificado-a1/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Estender `getDashboardStats(db, { days = 30, referenceDate })` em `src/services/dispatcher.js` para calcular a lista de clientes ativos com `cert_valid_until` vencido ou vencendo em até `days` dias (15, 30 ou 60), classificados por urgência (`vencido`, `critico`, `atencao`). Adicionar `sendCertificateRenewalReminder(db, provider, { clientIds, days })` reutilizando `renderTemplate` e `dispatch_logs` com o template padrão de renovação (criado de forma idempotente em `src/db.js`). Na UI (`public/index.html`, `public/app.js`), incluir o card de alerta, o seletor `15/30/60 dias`, a tabela de vencimentos e os botões de envio individual ("Avisar Renovação") e em lote ("Avisar Todos").

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| I. Reuso do motor de templates e histórico | Lembretes de renovação gravam em `dispatch_logs` e geram links `wa.me` | respeita |
| II. Segurança com datas | Ignora datas vazias/inválidas sem quebrar o Dashboard | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Cálculo de dias restantes em UTC/meia-noite (`YYYY-MM-DD`) no servidor | Evita discrepância de fuso horário entre datas ISO sem hora | Cálculo apenas no frontend | 🟡 |
| D-02 | Seed idempotente por título para o template "Renovação de Certificado A1" em `src/db.js` | Garante disponibilidade mesmo em bancos já populados | Exigir criação manual pelo usuário | 🟡 |

## 4. Premissas

- Nenhuma `[DÚVIDA]` pendente.

## 5. Delta arquitetural

| Componente | Arquivo de origem | Tipo de mudança | Resumo |
|---|---|---|---|
| `template-engine` | `_reversa_sdd/sdd/template-engine.md` | regra-nova | Seed idempotente do template de renovação em `src/db.js` |
| `reminder-dispatcher` | `_reversa_sdd/sdd/reminder-dispatcher.md` | regra-alterada | Alertas no Dashboard, endpoint `POST /api/dispatch/cert-renewal` e painel na UI |

## 6. Delta no modelo de dados

- Resumo das mudanças: Nenhuma alteração de schema; utiliza `clients.cert_valid_until` e `dispatch_logs` existentes.

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| `GET /api/dashboard?days=30` e `POST /api/dispatch/cert-renewal` | HTTP JSON | `_reversa_forward/004-alertas-certificado-a1/interfaces/certificate-alerts.md` |

## 8. Plano de migração

n/a

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| `cert_valid_until` mal formatado no banco | Baixo | Baixa | Validar regex `/^\d{4}-\d{2}-\d{2}$/` antes de calcular diferença de dias |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes automatizados de alertas e disparo de renovação passando em `npm test`

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
