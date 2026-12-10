# Disparador — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `disparador` (`src/services/dispatcher.js`, `src/server.js`).

## Pré-requisitos
- [ ] Units `clientes`, `templates`, `provedores-whatsapp`, `email-smtp` e `configuracoes` implementadas

## Tarefas

- [ ] T-01, Implementar CRUD e toggle de `reminder_rules` (`day_of_month` 1–28)
  - Origem no legado: `src/services/dispatcher.js:42-102`
  - Critério de pronto: Regras criadas, listadas, alternadas e excluídas corretamente
  - Confiança: 🟢

- [ ] T-02, Implementar `processRulesForDate` e `sendAdHoc` com idempotência e e-mail simultâneo
  - Origem no legado: `src/services/dispatcher.js:118-356`
  - Critério de pronto: Reexecução na mesma competência pula envios já concluídos
  - Confiança: 🟢

- [ ] T-03, Implementar `getExpiringCertificates`, `sendCertificateRenewalReminder` e `processCertificateAlerts`
  - Origem no legado: `src/services/dispatcher.js:423-668`
  - Critério de pronto: Urgências e marcos idempotentes funcionando em `cert_alert_dispatches`
  - Confiança: 🟢

- [ ] T-04, Implementar `listLogs`, `getDashboardStats`, rotas `/api/*` e agendador horário
  - Origem no legado: `src/services/dispatcher.js:358-411,670-698`, `src/server.js:229-320,353-362`
  - Critério de pronto: Dashboard, filtros de log e endpoints de disparo operacionais
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar idempotência de regras mensais e alertas de certificado A1
- [ ] TT-02, Testar envio avulso, filtros de logs e estatísticas do dashboard

## Ordem Sugerida
1. `T-01` → `T-02` → `T-03` → `T-04` → `TT-01`/`TT-02`.

## Lacunas Pendentes (🔴)
- Definir se falhas de envio devem entrar em fila de retry na nova stack.
