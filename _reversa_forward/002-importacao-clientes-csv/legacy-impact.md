# Legacy Impact: 002-importacao-clientes-csv

> Feature greenfield sobre base criada por `/reversa-new` (âncora: `prd.md` + specs SDD).
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/services/csv-import.js` | `client-management` | `componente-novo` | MEDIUM | Parser CSV, pré-visualização e commit em transação |
| `tests/csv-import.test.js` | `client-management` | `componente-novo` | LOW | Testes automatizados do importador CSV |
| `src/server.js` | `client-management` | `regra-nova` | MEDIUM | 3 novos endpoints `/api/clients/import/*` |
| `public/index.html` | `client-management` | `regra-nova` | LOW | Botão "Importar CSV" e modal de pré-visualização |
| `public/styles.css` | `client-management` | `regra-nova` | LOW | Estilos `.modal-wide`, `.csv-table-wrap` e `.badge-warn` |
| `public/app.js` | `client-management` | `regra-nova` | MEDIUM | Fluxo de upload, preview e commit CSV |

## Preservadas

- N/A (regras de cadastro individual em `src/services/clients.js` preservadas e reutilizadas).

## Modificadas

- N/A.
