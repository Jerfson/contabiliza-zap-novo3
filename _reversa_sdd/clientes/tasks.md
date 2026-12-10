# Clientes — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `clientes` (`src/services/clients.js`, `src/server.js`).

## Pré-requisitos
- [ ] Tabela `clients` criada com colunas `document` e `cert_valid_until` (`src/db.js:19-31,113-121`)

## Tarefas

- [ ] T-01, Implementar `normalizeWhatsapp` e `parseTags`
  - Origem no legado: `src/services/clients.js:13-37`
  - Critério de pronto: Números BR recebem DDI `55`; fora de 10–15 dígitos gera `400`; tags normalizadas e sem duplicatas
  - Confiança: 🟢

- [ ] T-02, Implementar `listClients`, `getClientById`, `createClient` e `updateClient`
  - Origem no legado: `src/services/clients.js:62-140`
  - Critério de pronto: CRUD completo com validação de unicidade (`409`) e filtros por `search`, `status` e `tag`
  - Confiança: 🟢

- [ ] T-03, Implementar `deleteOrDeactivateClient` com preservação de logs
  - Origem no legado: `src/services/clients.js:142-154`
  - Critério de pronto: Inativa se houver `dispatch_logs`, exclui fisicamente caso contrário
  - Confiança: 🟢

- [ ] T-04, Expor rotas `/api/clients` e `/api/clients/:id` protegidas por sessão
  - Origem no legado: `src/server.js:160-201`
  - Critério de pronto: Status codes `200`, `201`, `400`, `404`, `409`, `401` respeitados
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar normalização de WhatsApp, criação, conflito `409` e filtros
- [ ] TT-02, Testar exclusão física vs inativação quando existe log em `dispatch_logs`

## Ordem Sugerida
1. `T-01` → `T-02` → `T-03` → `T-04` → `TT-01`/`TT-02`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
