# Data Delta: Cadastro via Certificado Digital A1

## Alterações na tabela `clients`

```sql
ALTER TABLE clients ADD COLUMN document TEXT NOT NULL DEFAULT '';
ALTER TABLE clients ADD COLUMN cert_valid_until TEXT NOT NULL DEFAULT '';
```

- Migração aplicada de forma idempotente em `src/db.js` verificando `PRAGMA table_info(clients)`.
- `document`: armazena CNPJ ou CPF formatado ou em dígitos (opcional, padrão `''`).
- `cert_valid_until`: data ISO `YYYY-MM-DD` da validade do certificado A1 (opcional, padrão `''`).
