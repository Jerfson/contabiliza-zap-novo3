# Data Delta: 009-auto-alertas-certificado-a1

> Feature: Disparo Automático de Alertas de Certificado A1
> Data: `2026-11-23`

## Nova tabela em `src/db.js`

```sql
CREATE TABLE IF NOT EXISTS cert_alert_dispatches (
  client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
  cert_valid_until TEXT NOT NULL,
  milestone TEXT NOT NULL,
  sent_at TEXT NOT NULL,
  PRIMARY KEY (client_id, cert_valid_until, milestone)
);
```

## Novas chaves em `app_settings`
- `cert_auto_enabled`: `'true'` | `'false'` (padrão `'false'`)
- `cert_auto_milestones`: string CSV de inteiros não negativos (padrão `'30,15,7,0'`)
