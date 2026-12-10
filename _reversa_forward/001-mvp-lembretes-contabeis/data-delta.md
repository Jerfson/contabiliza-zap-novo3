# Data Delta: MVP Lembretes Automáticos

> Identificador: `001-mvp-lembretes-contabeis`
> Data: `2026-11-23`

## Schema inicial SQLite (`data/balcao.sqlite`)

```sql
CREATE TABLE IF NOT EXISTS clients (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  company TEXT DEFAULT '',
  whatsapp TEXT NOT NULL UNIQUE,
  email TEXT DEFAULT '',
  tags TEXT DEFAULT '[]',
  active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS templates (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  category TEXT NOT NULL CHECK(category IN ('maquininha', 'imposto', 'aviso')),
  body TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reminder_rules (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  template_id INTEGER NOT NULL REFERENCES templates(id),
  category TEXT NOT NULL CHECK(category IN ('maquininha', 'imposto', 'aviso')),
  day_of_month INTEGER NOT NULL CHECK(day_of_month BETWEEN 1 AND 28),
  target_tag TEXT DEFAULT '',
  active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dispatch_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  rule_id INTEGER REFERENCES reminder_rules(id),
  client_id INTEGER NOT NULL REFERENCES clients(id),
  template_id INTEGER REFERENCES templates(id),
  category TEXT NOT NULL CHECK(category IN ('maquininha', 'imposto', 'aviso')),
  competence TEXT NOT NULL,
  rendered_message TEXT NOT NULL,
  channel TEXT NOT NULL DEFAULT 'whatsapp_local',
  status TEXT NOT NULL CHECK(status IN ('agendado', 'enviado', 'falhou')),
  error_message TEXT DEFAULT '',
  sent_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_dispatch_idempotency
  ON dispatch_logs(rule_id, client_id, competence, status);
```
