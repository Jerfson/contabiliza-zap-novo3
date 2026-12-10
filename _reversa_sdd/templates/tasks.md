# Templates — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `templates` (`src/services/templates.js`, `src/db.js`).

## Pré-requisitos
- [ ] Tabela `templates` criada e seeds iniciais configurados (`src/db.js:33-40,127-180`)

## Tarefas

- [ ] T-01, Implementar `renderTemplate` com substituição segura e lista `unknownVars`
  - Origem no legado: `src/services/templates.js:12-37`
  - Critério de pronto: Substitui as 5 variáveis suportadas e preserva desconhecidas
  - Confiança: 🟢

- [ ] T-02, Implementar CRUD de templates e bloqueio `409` quando vinculado a regras
  - Origem no legado: `src/services/templates.js:39-105`
  - Critério de pronto: CRUD completo respeitando categorias válidas e integridade referencial
  - Confiança: 🟢

- [ ] T-03, Expor rotas `/api/templates*` protegidas por sessão
  - Origem no legado: `src/server.js:203-227`
  - Critério de pronto: Endpoints GET, POST, preview, PUT e DELETE funcionais
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar `renderTemplate` e bloqueio de exclusão `409` quando em uso por regra

## Ordem Sugerida
1. `T-01` → `T-02` → `T-03` → `TT-01`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
