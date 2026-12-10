# Actions: Canal de Envio por E-mail (SMTP)

> Identificador: `008-canal-email-smtp`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/008-canal-email-smtp/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 7 |
| Paralelizáveis (`[//]`) | 4 |
| Maior cadeia de dependência | 5 |

## Fase 1, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Estender `src/services/settings.js` com `smtp_enabled`, `smtp_host`, `smtp_port`, `smtp_secure`, `smtp_user`, `smtp_password` (mascarada) e `smtp_from` | - | `[//]` | `src/services/settings.js` | 🟢 | `[X]` |
| T002 | Criar `src/services/smtp.js` com `SmtpEmailProvider` (`node:net`/`node:tls`, timeout 10s, `testConnection`, `send`) e `resolveActiveEmailProvider` | T001 | - | `src/services/smtp.js` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Criar `tests/smtp.test.js` cobrindo mascaramento de senha SMTP, `testConnection`, envio simultâneo e falha para cliente sem e-mail | T002 | `[//]` | `tests/smtp.test.js` | 🟢 | `[X]` |

## Fase 3, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Integrar `emailProvider` opcional para envio simultâneo (WhatsApp + SMTP) em `processRulesForDate`, `sendAdHoc` e `sendCertificateRenewalReminder` em `src/services/dispatcher.js` | T002 | `[//]` | `src/services/dispatcher.js` | 🟢 | `[X]` |
| T005 | Adicionar `POST /api/settings/test-smtp` e repassar `resolveActiveEmailProvider(db)` nos disparos e no agendador em `src/server.js` | T004 | - | `src/server.js` | 🟢 | `[X]` |
| T006 | Adicionar seção **E-mail (SMTP)** e botão **Testar Conexão SMTP** na aba Configurações em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T007 | Implementar carregamento, salvamento e teste de conexão SMTP em `public/app.js` | T005, T006 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 7 ações concluídas com sucesso; `npm test` passou 21/21 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 7 ações concluídas por `/reversa-coding` | reversa |
