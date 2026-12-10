---
schemaVersion: 1
generatedAt: "2026-11-27T10:12:40-03:00"
reversa:
  version: "1.3.6"
  kind: target_data_model
  producedBy: designer
---

# Target Data Model

> Modelo de dados SQLite para o sistema alvo, mantendo **100% de compatibilidade** com `data/balcao.sqlite` do legado.

## Entidades de Dados

| Tabela | Contexto Dono | PK | Origem no Legado |
|---|---|---|---|
| `clients` | Clientes e Certificados | `id` (`INTEGER`) | Preservada (`src/db.js:19-31`) |
| `templates` | Mensageria e Disparos | `id` (`INTEGER`) | Preservada (`src/db.js:33-40`) |
| `reminder_rules` | Mensageria e Disparos | `id` (`INTEGER`) | Preservada (`src/db.js:42-51`) |
| `dispatch_logs` | Mensageria e Disparos | `id` (`INTEGER`) | Preservada (`src/db.js:53-65`) |
| `cert_alert_dispatches` | Mensageria e Disparos | `(client_id, cert_valid_until, milestone)` | Preservada (`src/db.js:94-100`) |
| `app_settings` | Canais e Configurações | `key` (`TEXT`) | Preservada (`src/db.js:70-74`) |
| `auth_users` | Identidade e Acesso | `id` (`INTEGER`) | Preservada (`src/db.js:76-82`) |
| `auth_sessions` | Identidade e Acesso | `token` (`TEXT`) | Preservada (`src/db.js:84-89`) |

## DDL e Restrições
- `PRAGMA foreign_keys = ON;` obrigatório em toda conexão.
- Índices preservados: `idx_dispatch_idempotency(rule_id, client_id, competence, status)` e `idx_auth_sessions_expires(expires_at)`.
- Check constraints preservadas: `templates.category`, `reminder_rules.day_of_month BETWEEN 1 AND 28`, `dispatch_logs.status IN ('agendado', 'enviado', 'falhou')`.
