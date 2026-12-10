# Data Delta: 006-autenticacao-simples

> Feature: Autenticação Simples (Login e Senha)
> Data: `2026-11-23`

## Novas tabelas em `src/db.js`

```sql
CREATE TABLE IF NOT EXISTS auth_users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS auth_sessions (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES auth_users(id) ON DELETE CASCADE,
  expires_at TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_auth_sessions_expires
  ON auth_sessions(expires_at);
```

## Impacto em tabelas existentes
- Nenhuma tabela existente (`clients`, `templates`, `reminder_rules`, `dispatch_logs`, `app_settings`) é alterada.
- A regra de usuário único administrativo é garantida na camada de serviço (`setupInitialUser` verifica `COUNT(*) > 0` em `auth_users` e retorna `AppError(..., 409)`).
