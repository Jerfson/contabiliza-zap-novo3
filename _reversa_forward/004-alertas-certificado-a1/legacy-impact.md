# Legacy Impact: 004-alertas-certificado-a1

> Feature greenfield sobre base criada por `/reversa-new` (âncora: `prd.md` + specs SDD).
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/db.js` | `template-engine` | `regra-nova` | LOW | Seed idempotente `ensureRenewalTemplate` para template de renovação |
| `src/services/dispatcher.js` | `reminder-dispatcher` | `regra-nova` | MEDIUM | `getExpiringCertificates`, `sendCertificateRenewalReminder` e extensão de `getDashboardStats` |
| `tests/cert-alerts.test.js` | `reminder-dispatcher` | `componente-novo` | LOW | Testes automatizados de urgência, janela 15/30/60 e disparo de renovação |
| `tests/core.test.js` | `template-engine` | `regra-alterada` | LOW | Atualização da contagem de seed de 3 para 4 templates |
| `src/server.js` | `reminder-dispatcher` | `regra-nova` | MEDIUM | Query `days` em `GET /api/dashboard` e rota `POST /api/dispatch/cert-renewal` |
| `public/index.html` | `reminder-dispatcher` | `regra-nova` | LOW | Card e seção "Certificados A1 em Alerta" com seletor e botão em lote |
| `public/app.js` | `reminder-dispatcher` | `regra-nova` | MEDIUM | Renderização de alertas, badges de urgência e ações de aviso |

## Preservadas

- N/A.

## Modificadas

- N/A.
