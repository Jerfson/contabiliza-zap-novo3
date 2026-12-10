# Legacy Impact: 007-filtros-historico

> Feature greenfield, sem legado pré-existente. Âncora: `prd.md` + specs SDD.
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/services/dispatcher.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | `listLogs` com `WHERE` parametrizado antes do `LIMIT` para `clientId`, `category`, `status`, `competence`, `from` e `to` |
| `tests/core.test.js` | `reminder-dispatcher` | `componente-novo` | LOW | Cobertura de filtros combinados e base >100 logs |
| `src/server.js` | `reminder-dispatcher` | `componente-novo` | LOW | Repasse de `competence`, `from` e `to` em `GET /api/logs` |
| `public/index.html` | `reminder-dispatcher` | `componente-novo` | LOW | Controles de Cliente, Competência, Período e Limpar filtros |
| `public/app.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | População de `#filter-log-client`, envio dos parâmetros e reset de filtros |

## Preservadas

- N/A (cenário greenfield).

## Modificadas

- N/A (cenário greenfield).
