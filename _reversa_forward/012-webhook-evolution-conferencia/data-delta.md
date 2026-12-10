# Data Delta: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`
> Referência base: `_reversa_forward/011-recebimento-por-competencia/data-delta.md`

## 1. Alterações em tabelas existentes

### Tabela `client_receipts`

| Coluna | Tipo | Nulo | Padrão | Operação | Descrição |
|--------|------|------|--------|----------|-----------|
| `status` | `TEXT` | `NOT NULL` | `'received'` | **ADD** | Estado do recebimento (`'in_review'` ou `'received'`) |

### Tabela `app_settings` (chave lógica)

| Chave | Valor padrão | Descrição |
|-------|--------------|-----------|
| `evolution_webhook_secret` | `''` | Token secreto opcional para autenticar chamadas em `POST /api/webhooks/evolution` |

## 2. Script SQL de migração idempotente

```sql
-- Aplicado via ensure_receipt_status_column(db) quando 'status' não existir em PRAGMA table_info(client_receipts):
ALTER TABLE client_receipts ADD COLUMN status TEXT NOT NULL DEFAULT 'received';
```
