# Configurações — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `configuracoes` (`src/services/settings.js`).

## Pré-requisitos
- [ ] Tabela `app_settings` criada (`src/db.js:70-74`)

## Tarefas

- [ ] T-01, Implementar `parseCertMilestones`, `getRawSettings` e `getPublicSettings`
  - Origem no legado: `src/services/settings.js:7-69`
  - Critério de pronto: Defaults aplicados e segredos mascarados na saída pública
  - Confiança: 🟢

- [ ] T-02, Implementar `updateSettings` com validações e preservação de segredos, e expor `GET/PUT /api/settings`
  - Origem no legado: `src/services/settings.js:74-136`, `src/server.js:278-284`
  - Critério de pronto: Upsert idempotente e preservação de segredos vazios validados
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar mascaramento de segredos e preservação ao atualizar outros campos

## Ordem Sugerida
1. `T-01` → `T-02` → `TT-01`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
