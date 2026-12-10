# Data Delta: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`
> Referência base: `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido`

## 1. Novas tabelas

### Tabela `client_receipts`

| Coluna | Tipo | Nulo | Padrão | Chave | Descrição |
|--------|------|------|--------|-------|-----------|
| `client_id` | `INTEGER` | `NOT NULL` | - | `PK, FK -> clients(id) ON DELETE CASCADE` | Cliente que entregou os documentos |
| `competence` | `TEXT` | `NOT NULL` | - | `PK` | Competência no formato `YYYY-MM` |
| `notes` | `TEXT` | `NOT NULL` | `''` | - | Observação opcional da baixa |
| `received_at` | `TEXT` | `NOT NULL` | - | - | Timestamp ISO 8601 UTC da confirmação |

## 2. DDL SQL

```sql
CREATE TABLE IF NOT EXISTS client_receipts (
  client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
  competence TEXT NOT NULL,
  notes TEXT NOT NULL DEFAULT '',
  received_at TEXT NOT NULL,
  PRIMARY KEY (client_id, competence)
);
```
