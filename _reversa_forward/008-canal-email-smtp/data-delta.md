# Data Delta: 008-canal-email-smtp

> Feature: Canal de Envio por E-mail (SMTP)
> Data: `2026-11-23`

## Novas chaves em `app_settings`
- `smtp_enabled`: `'true'` | `'false'` (padrão `'false'`)
- `smtp_host`: string (ex.: `smtp.gmail.com`)
- `smtp_port`: string numérica (padrão `'587'`)
- `smtp_secure`: `'starttls'` | `'tls'` | `'none'` (padrão `'starttls'`)
- `smtp_user`: string
- `smtp_password`: string (mascarada no GET)
- `smtp_from`: string (e-mail remetente)

## Impacto em `dispatch_logs`
- A coluna `channel` passa a receber `'email_smtp'` além de `'whatsapp_local'` e `'evolution_api'`. Não há restrição `CHECK` na coluna `channel` em `src/db.js`.
