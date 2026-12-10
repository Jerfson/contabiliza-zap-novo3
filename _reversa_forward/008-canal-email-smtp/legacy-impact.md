# Legacy Impact: 008-canal-email-smtp

> Feature greenfield, sem legado pré-existente. Âncora: `prd.md` + specs SDD.
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/services/settings.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Chaves SMTP com mascaramento de `smtp_password` no GET e preservação quando vazia |
| `src/services/smtp.js` | `reminder-dispatcher` | `componente-novo` | HIGH | `SmtpEmailProvider` (`node:net`/`node:tls`, timeout 10s, `testConnection`, `send`) e `resolveActiveEmailProvider` |
| `tests/smtp.test.js` | `reminder-dispatcher` | `componente-novo` | LOW | Cobertura de mascaramento SMTP, conexão, envio simultâneo e cliente sem e-mail |
| `src/services/dispatcher.js` | `reminder-dispatcher` | `componente-novo` | HIGH | Helper `sendSimultaneousEmail` integrado a regras, avisos avulsos e alertas A1 |
| `src/server.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Rota `POST /api/settings/test-smtp` e injeção de `resolveActiveEmailProvider(db)` |
| `public/index.html` | `reminder-dispatcher` | `componente-novo` | LOW | Seção **E-mail (SMTP — envio simultâneo)** na aba Configurações |
| `public/app.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Carregamento, salvamento e teste de conexão SMTP |

## Preservadas

- N/A (cenário greenfield).

## Modificadas

- N/A (cenário greenfield).
