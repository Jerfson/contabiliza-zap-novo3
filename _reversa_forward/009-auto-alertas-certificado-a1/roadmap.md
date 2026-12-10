# Roadmap: Disparo Automático de Alertas de Certificado A1

> Identificador: `009-auto-alertas-certificado-a1`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/009-auto-alertas-certificado-a1/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Adicionar configuração de automação para Certificados A1 (`cert_auto_enabled` e `cert_auto_milestones` com padrão `30,15,7,0`) em `src/services/settings.js`, criar a tabela de idempotência `cert_alert_dispatches` em `src/db.js` chaveada por `(client_id, cert_valid_until, milestone)` (incluindo o marco `'expired'` para vencidos) e implementar `processCertificateAlerts` em `src/services/dispatcher.js` integrado ao agendador horário e ao envio simultâneo (WhatsApp + E-mail SMTP). Na UI, adicionar o card de configuração e acionamento manual na aba **Automações**.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Idempotência determinística (`_reversa_sdd/sdd/reminder-dispatcher.md#3`) | Chave primária composta `(client_id, cert_valid_until, milestone)` impede duplicidade no mesmo ciclo e libera novo ciclo quando `cert_valid_until` é atualizada | respeita |
| Portabilidade local (`_reversa_sdd/prd.md#6`) | Usa apenas SQLite local e o agendador `setInterval` já existente em `src/server.js` | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Tabela dedicada `cert_alert_dispatches (client_id, cert_valid_until, milestone, sent_at)` com `PRIMARY KEY (client_id, cert_valid_until, milestone)` | Garante idempotência no nível do banco para cada certificado e marco sem sobrecarregar `competence` de `dispatch_logs` | Reusar `dispatch_logs.competence` com strings artificiais (frágil para consultas de competência) | 🟢 |
| D-02 | Persistir `cert_auto_enabled` e `cert_auto_milestones` em `app_settings` | Reutiliza a infraestrutura existente de `settings.js` e `PUT /api/settings` | Criar tabela separada apenas para 2 flags | 🟢 |
| D-03 | Suportar `force: true` no endpoint manual `/api/dispatch/run-cert-alerts` | Permite testar o disparo na hora mesmo antes de habilitar a execução periódica, mantendo a idempotência | Exigir ativação prévia até para teste manual | 🟡 |

## 4. Premissas

> Nenhuma premissa pendente.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `database` (`src/db.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `delta-de-dados` | Criação da tabela `cert_alert_dispatches` |
| `settings` (`src/services/settings.js`) | `_reversa_sdd/addenda/008-canal-email-smtp.md` | `regra-alterada` | Adiciona `cert_auto_enabled` e `cert_auto_milestones` (padrão `[30, 15, 7, 0]`) |
| `reminder-dispatcher` (`src/services/dispatcher.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `regra-nova` | Adiciona `processCertificateAlerts` com idempotência por certificado/marco e envio multicanal |
| `http-server` (`src/server.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `contrato-alterado` | Adiciona `POST /api/dispatch/run-cert-alerts` e chama `processCertificateAlerts` no agendador |
| `web-ui` (`public/index.html`, `public/app.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `regra-nova` | Adiciona card **Alertas Automáticos de Certificado A1** na aba Automações |

## 6. Delta no modelo de dados

- Resumo das mudanças: nova tabela `cert_alert_dispatches` e novas chaves `cert_auto_enabled` / `cert_auto_milestones` em `app_settings`.
- Detalhe completo em: `_reversa_forward/009-auto-alertas-certificado-a1/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| Execução de alertas automáticos A1 | HTTP | `_reversa_forward/009-auto-alertas-certificado-a1/interfaces/cert-auto-alerts.md` |

## 8. Plano de migração

1. `openDatabase()` executa `CREATE TABLE IF NOT EXISTS cert_alert_dispatches` de forma idempotente em bancos existentes.
2. `cert_auto_enabled` inicia `false` por padrão para não disparar mensagens inesperadas imediatamente após atualização.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Disparo inesperado ao atualizar sistema com certificados antigos vencidos | médio | alta | Iniciar `cert_auto_enabled` como `false` até o analista ativar explicitamente |
| Usuário informar marcos inválidos (negativos ou texto) na UI | baixo | média | Validar `parseMilestones` no backend retornando HTTP 400 claro |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes em `tests/cert-alerts.test.js` cobrindo marcos configuráveis, marco `expired`, idempotência e renovação de `cert_valid_until`
- [ ] `npm test` passando integralmente
- [ ] `regression-watch.md` gerado

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
