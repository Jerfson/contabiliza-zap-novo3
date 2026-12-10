# Investigation: 009-auto-alertas-certificado-a1

> Feature: Disparo Automático de Alertas de Certificado A1
> Data: `2026-11-23`

## Pontos observados no código atual
- `src/services/dispatcher.js`: `sendCertificateRenewalReminder` já resolve o template `'Renovação de Certificado A1'`, formata `{{vencimento}}` para `DD/MM/YYYY` e usa `sendSimultaneousEmail`.
- `src/server.js`: já possui um agendador `setInterval(..., 60 * 60 * 1000)` que chama `processRulesForDate`. Basta adicionar a chamada a `processCertificateAlerts`.
- `public/index.html`: a aba `#tab-automations` exibe o formulário de regras mensais e a lista de regras, sendo o local natural para o card de automação de Certificado A1.
