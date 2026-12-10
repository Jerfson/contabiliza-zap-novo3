# Investigation: 008-canal-email-smtp

> Feature: Canal de Envio por E-mail (SMTP)
> Data: `2026-11-23`

## Contexto técnico analisado
- `src/services/settings.js`: persiste chaves em `app_settings` e mascara `evolution_api_key` com `'••••••••'` no `getPublicSettings`. O mesmo padrão deve ser aplicado a `smtp_password`.
- `src/services/dispatcher.js`: `processRulesForDate`, `sendAdHoc` e `sendCertificateRenewalReminder` usam `provider.send({ client, message, category })`. Com a adição de um parâmetro opcional `emailProvider = null`, podemos executar o envio simultâneo sem quebrar nenhuma assinatura existente.
- Protocolo SMTP: `EHLO` → (`STARTTLS` se configurado) → `AUTH LOGIN` (base64 user/pass) → `MAIL FROM:<...>` → `RCPT TO:<...>` → `DATA` (headers MIME UTF-8 + Subject + body) → `QUIT`, com timeout de 10s no socket.
