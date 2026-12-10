# Interface HTTP: Alertas Automáticos de Certificado A1

## `GET /api/settings` e `PUT /api/settings`
Passam a incluir:
- `cert_auto_enabled`: boolean (padrão `false`)
- `cert_auto_milestones`: number[] (padrão `[30, 15, 7, 0]`) ou string CSV no `PUT`

## `POST /api/dispatch/run-cert-alerts`
- **Request:** `{ "force"?: boolean }`
- **200 OK:**
```json
{
  "skippedDisabled": false,
  "sent": 2,
  "skipped": 0,
  "failed": 0,
  "logs": []
}
```
- **401 Unauthorized:** quando sem sessão autenticada.
