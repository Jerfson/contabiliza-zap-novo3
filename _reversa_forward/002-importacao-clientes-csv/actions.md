# Actions: Importação de Clientes em Lote via CSV

> Identificador: `002-importacao-clientes-csv`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/002-importacao-clientes-csv/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 6 |
| Paralelizáveis (`[//]`) | 2 |
| Maior cadeia de dependência | 4 |

## Fase 1, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Criar `src/services/csv-import.js` com parser CSV (`,` e `;`, aspas, BOM), mapeamento de sinônimos de cabeçalho, `previewClientsCsv` e `commitClientsCsv` em transação | - | `[//]` | `src/services/csv-import.js` | 🟡 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T002 | Criar `tests/csv-import.test.js` cobrindo separador `;` e `,`, BOM, sinônimos, duplicados no CSV/banco e commit transacional | T001 | `[//]` | `tests/csv-import.test.js` | 🟡 | `[X]` |

## Fase 3, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Adicionar endpoints `GET /api/clients/import/template`, `POST /api/clients/import/preview` e `POST /api/clients/import/commit` em `src/server.js` | T001 | - | `src/server.js` | 🟡 | `[X]` |
| T004 | Adicionar botão "Importar CSV" e modal de upload/pré-visualização na aba Clientes em `public/index.html` | T003 | - | `public/index.html` | 🟡 | `[X]` |
| T005 | Adicionar estilos para modal amplo e tabela de pré-visualização em `public/styles.css` | T004 | `[//]` | `public/styles.css` | 🟡 | `[X]` |
| T006 | Implementar lógica de leitura de arquivo `.csv`, chamada de preview, exibição de badges (`valid`/`duplicate`/`invalid`) e commit em `public/app.js` | T004 | - | `public/app.js` | 🟡 | `[X]` |

## Notas de execução

- Todas as 6 ações executadas com sucesso; `npm test` passou 8/8 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 6 ações concluídas por `/reversa-coding` | reversa |
