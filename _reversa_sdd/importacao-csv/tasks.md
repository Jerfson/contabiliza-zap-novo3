# Importação CSV — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `importacao-csv` (`src/services/csv-import.js`).

## Pré-requisitos
- [ ] Unit `clientes` implementada (`normalizeWhatsapp`, `parseTags`, tabela `clients`)

## Tarefas

- [ ] T-01, Implementar normalização de cabeçalhos NFD, detecção de delimitador e parser CSV com aspas
  - Origem no legado: `src/services/csv-import.js:12-75`
  - Critério de pronto: Suporta `,` e `;`, aliases de coluna e tags entre aspas
  - Confiança: 🟢

- [ ] T-02, Implementar `previewClientsCsv` com limites (2 MB, 2000 linhas) e classificação `valid`/`duplicate`/`invalid`
  - Origem no legado: `src/services/csv-import.js:80-175`
  - Critério de pronto: Detecta duplicados no banco e dentro do mesmo CSV
  - Confiança: 🟢

- [ ] T-03, Implementar `commitClientsCsv` em transação atômica e expor rotas `/api/clients/import/*`
  - Origem no legado: `src/services/csv-import.js:180-209`, `src/server.js:172-186`
  - Critério de pronto: Apenas linhas `valid` são persistidas; template CSV baixável
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar preview e commit com linhas válidas, duplicadas (banco e CSV) e inválidas

## Ordem Sugerida
1. `T-01` → `T-02` → `T-03` → `TT-01`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
