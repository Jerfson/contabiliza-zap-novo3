# Legacy Impact: 009-auto-alertas-certificado-a1

> Feature greenfield, sem legado pré-existente. Âncora: `prd.md` + specs SDD.
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/db.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Criação da tabela de idempotência `cert_alert_dispatches` |
| `src/services/settings.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Suporte a `cert_auto_enabled` e `cert_auto_milestones` com validação |
| `src/services/dispatcher.js` | `reminder-dispatcher` | `componente-novo` | HIGH | `processCertificateAlerts` com marcos configuráveis, `expired`, idempotência e envio multicanal |
| `tests/cert-alerts.test.js` | `reminder-dispatcher` | `componente-novo` | LOW | Cobertura de marcos, vencidos, idempotência e renovação |
| `src/server.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Rota `POST /api/dispatch/run-cert-alerts` e chamada no agendador horário |
| `public/index.html` | `reminder-dispatcher` | `componente-novo` | LOW | Card **Alertas Automáticos de Certificado A1** na aba Automações |
| `public/app.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Carregamento/salvamento de automação A1 e execução imediata |

## Preservadas

- N/A (cenário greenfield).

## Modificadas

- N/A (cenário greenfield).
