---
schemaVersion: 1
generatedAt: "2026-11-27T10:12:40-03:00"
reversa:
  version: "1.3.6"
  kind: data_migration_plan
  producedBy: designer
---

# Data Migration Plan

> Como o schema alvo preserva integralmente as 8 tabelas de `data/balcao.sqlite`, não há ETL destrutivo — a migração é **in-place por compatibilidade direta** após backup.

## Mapeamento Legado → Novo
- Todas as 8 tabelas (`clients`, `templates`, `reminder_rules`, `dispatch_logs`, `cert_alert_dispatches`, `app_settings`, `auth_users`, `auth_sessions`) mantêm os mesmos nomes, colunas, tipos e chaves.
- **Compatibilidade de `auth_users.password_hash`:** Python `hashlib.scrypt(..., salt=salt.encode('utf-8'), n=16384, r=8, p=1, dklen=64)` produz o mesmo formato `salt:hex` do `crypto.scryptSync` do Node.js, permitindo que o usuário existente faça login sem redefinir senha.

## Estratégia de Cutover de Dados
1. Parar `node src/server.js`.
2. Copiar `data/balcao.sqlite` para `data/balcao.sqlite.bak`.
3. Iniciar `app/main.py` apontando para `data/balcao.sqlite` (executará `CREATE TABLE IF NOT EXISTS` e `ensure_client_certificate_columns` de forma idempotente).

## Validação de Qualidade Pós-Corte
- Verificar contagem de registros antes e depois em `clients`, `templates`, `reminder_rules`, `dispatch_logs` e `auth_users`.
- Testar login com a conta existente em `auth_users`.
