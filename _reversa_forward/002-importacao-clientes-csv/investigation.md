# Investigation: Importação de Clientes via CSV

> Identificador: `002-importacao-clientes-csv`
> Data: `2026-11-23`

## Análise do código existente
- `src/services/clients.js` já exporta `normalizeWhatsapp(raw)` e `parseTags(input)`. Podemos reutilizá-las diretamente no `src/services/csv-import.js` para garantir 100% de consistência com o cadastro individual.
- `src/server.js` lê corpo JSON com `readJsonBody(req)`. Limitar `csvText` a ~2 MB e retornar HTTP 400 se exceder ou estiver vazio mantém o servidor simples e seguro.
- No Excel em português, arquivos CSV costumam vir com BOM UTF-8 (`\uFEFF`) e separador `;`. O parser deve remover `\uFEFF`, normalizar `\r\n` para `\n` e detectar `;` vs `,` contando ocorrências na primeira linha.
