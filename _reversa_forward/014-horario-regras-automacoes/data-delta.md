# Data Delta: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`

## 1. Alterações em tabelas existentes

### `reminder_rules` (`app/core/db.py`)

| Coluna | Tipo / Constraint | Padrão | Ação |
|--------|-------------------|--------|------|
| `send_time` | `TEXT NOT NULL` | `'00:00'` | Adicionada no `CREATE TABLE` e via migração idempotente `ensure_rule_send_time_column(db)` |

## 2. Migração idempotente

```python
def ensure_rule_send_time_column(db: sqlite3.Connection) -> None:
    cols = {row["name"] for row in db.execute("PRAGMA table_info(reminder_rules)").fetchall()}
    if "send_time" not in cols:
        db.execute("ALTER TABLE reminder_rules ADD COLUMN send_time TEXT NOT NULL DEFAULT '00:00';")
```

## 3. Ordenação em `list_rules`

`ORDER BY r.day_of_month ASC, r.send_time ASC, r.id ASC` para listar regras do mesmo dia em ordem cronológica de horário.
