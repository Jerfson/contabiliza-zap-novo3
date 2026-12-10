# Data Delta: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`
> Referência base: `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido`

## 1. Alterações em tabelas existentes

### Tabela `dispatch_logs`

| Coluna | Tipo | Nulo | Padrão | Operação | Descrição |
|--------|------|------|--------|----------|-----------|
| `retry_count` | `INTEGER` | `NOT NULL` | `0` | **ADD** | Quantidade de tentativas de reenvio executadas após a falha inicial |

## 2. Índices adicionados

| Índice | Tabela | Colunas | Finalidade |
|--------|--------|---------|------------|
| `idx_dispatch_retry` | `dispatch_logs` | `(status, retry_count)` | Acelerar consulta de registros elegíveis (`status = 'falhou' AND retry_count < 3`) no agendador horário |

## 3. Script SQL de migração idempotente

```sql
-- Aplicado via ensure_dispatch_retry_columns(db) quando 'retry_count' não existir em PRAGMA table_info(dispatch_logs):
ALTER TABLE dispatch_logs ADD COLUMN retry_count INTEGER NOT NULL DEFAULT 0;

CREATE INDEX IF NOT EXISTS idx_dispatch_retry
  ON dispatch_logs(status, retry_count);
```

## 4. Impacto em queries existentes

- `SELECT ... FROM dispatch_logs` em `list_logs` passa a incluir `l.retry_count` no retorno JSON para exibição no frontend.
- Nenhuma coluna existente foi removida ou renomeada; compatibilidade retroativa 100% preservada.
