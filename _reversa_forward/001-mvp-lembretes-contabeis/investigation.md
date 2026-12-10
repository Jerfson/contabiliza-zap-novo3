# Investigation: MVP Lembretes Automáticos

> Identificador: `001-mvp-lembretes-contabeis`
> Data: `2026-11-23`

## Ambiente verificado
- **Node.js:** `v24.18.0` (suporte nativo a `node:sqlite` `DatabaseSync` e `node:test`).
- **Banco de dados:** SQLite em arquivo local (`data/balcao.sqlite`), dispensando compilação nativa (`node-gyp`) no Windows.

## Padrões aplicados
- **Separação em camadas simples:**
  - `src/db.js`: conexão, schema e seed idempotente.
  - `src/services/clients.js`: normalização de WhatsApp e CRUD.
  - `src/services/templates.js`: interpolação determinística de variáveis `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}`.
  - `src/services/provider.js`: abstração `MessageProvider` + `LocalWhatsappProvider` (gera link `wa.me` e simula/registra envio).
  - `src/services/dispatcher.js`: processamento de regras mensais com idempotência por competência e disparo avulso.
  - `src/server.js`: roteador HTTP REST + arquivos estáticos em `public/`.
