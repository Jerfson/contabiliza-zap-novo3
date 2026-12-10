# Data Delta: Configurações e Evolution API

```sql
CREATE TABLE IF NOT EXISTS app_settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);
```

Chaves utilizadas:
- `provider_mode`: `'local'` | `'evolution'` (padrão `'local'`)
- `evolution_url`: URL base da Evolution API (ex.: `https://api.seu-dominio.com`)
- `evolution_instance`: nome da instância
- `evolution_api_key`: chave da API (mascarada no `GET /api/settings`)
