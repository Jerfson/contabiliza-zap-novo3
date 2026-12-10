# Interface: Importação de Clientes CSV

## `GET /api/clients/import/template`
- **Response `200 text/csv`**: Download do modelo `modelo-clientes.csv` com cabeçalho `nome,empresa,whatsapp,email,tags` e 2 linhas de exemplo.

## `POST /api/clients/import/preview`
- **Request JSON**: `{ "csvText": "nome,empresa,whatsapp,email,tags\n..." }`
- **Response `200 JSON`**:
  ```json
  {
    "delimiter": ",",
    "summary": { "total": 4, "valid": 2, "duplicate": 1, "invalid": 1 },
    "rows": [
      {
        "line": 2,
        "status": "valid | duplicate | invalid",
        "reason": "",
        "data": { "name": "...", "company": "...", "whatsapp": "5511...", "email": "...", "tags": ["maquininha"] }
      }
    ]
  }
  ```
- **Erros**: `400` se CSV vazio, sem linhas de dados ou sem colunas obrigatórias (`nome` e `whatsapp`).

## `POST /api/clients/import/commit`
- **Request JSON**: `{ "csvText": "..." }`
- **Comportamento**: Revalida o CSV no servidor, insere apenas as linhas `valid` em transação SQLite e ignora `duplicate` e `invalid`.
- **Response `200 JSON`**: `{ "imported": 2, "skippedDuplicates": 1, "skippedInvalid": 1 }`
