# Importação CSV — Design Técnico

> Design técnico da unit `importacao-csv` extraído de `src/services/csv-import.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| GET | `/api/clients/import/template` | - | `text/csv` (`modelo-clientes.csv`) | 200, 401 |
| POST | `/api/clients/import/preview` | `{ csvText: string }` | `{ delimiter, summary, rows }` | 200, 400, 401 |
| POST | `/api/clients/import/commit` | `{ csvText: string }` | `{ imported, skipped, summary }` | 200, 400, 401 |

## Fluxo Principal
1. Remove BOM (`\uFEFF`) e valida limites (`MAX_BYTES = 2 MB`, `MAX_ROWS = 2000`, mínimo 2 linhas).
2. Detecta delimitador (`;` ou `,`) e mapeia cabeçalhos via `normalizeHeaderKey` (NFD sem acentos) + `HEADER_ALIASES`.
3. Carrega `SELECT whatsapp FROM clients` em `existingSet` e mantém `seenInCsv`.
4. Para cada linha: valida `name`, normaliza `whatsapp`, verifica duplicidade no banco e no próprio CSV.
5. No commit, executa `BEGIN` → insere linhas `valid` → `COMMIT` (ou `ROLLBACK` em erro).

## Fluxos Alternativos
- **Cabeçalho sem `nome` ou `whatsapp`:** Lança `AppError(..., 400)`.
- **Aspas duplas e escape `""`:** `parseCsvLine` processa campos com vírgulas internas (ex: `"maquininha,simples"`).

## Dependências
- `src/services/clients.js` — `AppError`, `normalizeWhatsapp`, `parseTags`.
- `src/db.js` — tabela `clients`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Parser CSV próprio sem dependência externa | `src/services/csv-import.js:52-75` | 🟢 |
| Carga prévia de todos os `whatsapp` em `Set` para deduplicação O(1) | `src/services/csv-import.js:109-111` | 🟢 |

## Estado Interno
- Sem estado persistente além dos clientes inseridos na tabela `clients`.

## Observabilidade
- Retorna resumo estruturado `summary: { total, valid, duplicate, invalid }` e motivos por linha.

## Riscos e Lacunas
- 🟡 `previewClientsCsv` assume que quebras de linha dentro de campos entre aspas não ocorrem (faz `split(/\r?\n/)` antes de `parseCsvLine`).
