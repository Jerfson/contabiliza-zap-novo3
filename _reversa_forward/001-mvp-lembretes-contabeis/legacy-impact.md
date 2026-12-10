# Legacy Impact: 001-mvp-lembretes-contabeis

> Feature greenfield, sem legado pré-existente. Âncora: `prd.md` + specs SDD.
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos criados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `package.json` | Infraestrutura | `componente-novo` | LOW | Configuração do projeto Node.js ESM e scripts |
| `src/db.js` | `client-management`, `template-engine`, `reminder-dispatcher` | `componente-novo` | MEDIUM | Schema SQLite e seed de templates |
| `src/services/clients.js` | `client-management` | `componente-novo` | MEDIUM | Normalização de WhatsApp e CRUD de clientes |
| `src/services/templates.js` | `template-engine` | `componente-novo` | MEDIUM | Motor de templates e interpolação segura |
| `src/services/provider.js` | `reminder-dispatcher` | `componente-novo` | LOW | Provedor local e gerador de links `wa.me` |
| `src/services/dispatcher.js` | `reminder-dispatcher` | `componente-novo` | HIGH | Processamento idempotente e disparo avulso |
| `src/server.js` | Todos | `componente-novo` | MEDIUM | API REST HTTP e servidor de arquivos estáticos |
| `public/index.html` | Todos | `componente-novo` | LOW | Interface web principal |
| `public/styles.css` | Todos | `componente-novo` | LOW | Estilização responsiva |
| `public/app.js` | Todos | `componente-novo` | MEDIUM | Lógica SPA conectada à API REST |
| `tests/core.test.js` | Todos | `componente-novo` | LOW | Testes automatizados unitários e de integração |
| `README.md` | Documentação | `componente-novo` | LOW | Instruções de execução e testes |

## Diff conceitual por componente

- **client-management:** Criado do zero em `src/services/clients.js` + rotas `/api/clients`.
- **template-engine:** Criado do zero em `src/services/templates.js` + seed em `src/db.js` + rotas `/api/templates`.
- **reminder-dispatcher:** Criado do zero em `src/services/dispatcher.js` e `src/services/provider.js` + rotas `/api/rules`, `/api/dispatch`, `/api/logs`, `/api/dashboard`.

## Preservadas

- N/A (projeto greenfield, sem código legado pré-existente).

## Modificadas

- N/A (projeto greenfield, sem código legado pré-existente).
