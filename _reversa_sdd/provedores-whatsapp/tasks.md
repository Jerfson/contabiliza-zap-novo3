# Provedores WhatsApp — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `provedores-whatsapp` (`src/services/provider.js`).

## Pré-requisitos
- [ ] Unit `configuracoes` implementada (`getRawSettings`)

## Tarefas

- [ ] T-01, Implementar `buildWhatsappLink` e `LocalWhatsappProvider`
  - Origem no legado: `src/services/provider.js:9-38`
  - Critério de pronto: Link `wa.me` válido gerado e falha simulável em testes
  - Confiança: 🟢

- [ ] T-02, Implementar `EvolutionWhatsappProvider` (`testConnection` e `send`) com timeout de 10s e cliente HTTP injetável
  - Origem no legado: `src/services/provider.js:43-131`
  - Critério de pronto: Verifica `state === 'open'` e envia texto via REST
  - Confiança: 🟢

- [ ] T-03, Implementar `resolveActiveProvider` e rota `POST /api/settings/test-evolution`
  - Origem no legado: `src/services/provider.js:137-153`, `src/server.js:285-294`
  - Critério de pronto: Fallback automático para modo local quando incompleto
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar `testConnection` (open/closed/unconfigured) e `send` com mock HTTP

## Ordem Sugerida
1. `T-01` → `T-02` → `T-03` → `TT-01`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
