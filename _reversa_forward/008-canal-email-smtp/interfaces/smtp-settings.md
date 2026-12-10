# Interface HTTP: Configurações SMTP (`/api/settings` e `/api/settings/test-smtp`)

## `GET /api/settings`
Passa a incluir:
```json
{
  "smtp_enabled": false,
  "smtp_host": "",
  "smtp_port": 587,
  "smtp_secure": "starttls",
  "smtp_user": "",
  "smtp_from": "",
  "has_smtp_password": false,
  "smtp_password_masked": ""
}
```

## `PUT /api/settings`
Aceita os campos acima mais `smtp_password` (quando vazio, preserva a senha já salva).

## `POST /api/settings/test-smtp`
- **Request:** `{ "smtp_host"?, "smtp_port"?, "smtp_secure"?, "smtp_user"?, "smtp_password"?, "smtp_from"? }` (faz fallback para os valores salvos quando omitidos)
- **200 OK:** `{ "ok": boolean, "message": string }`
