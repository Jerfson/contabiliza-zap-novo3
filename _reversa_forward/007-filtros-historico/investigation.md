# Investigation: 007-filtros-historico

> Feature: Filtros Completos no Histórico de Envios
> Data: `2026-11-23`

## Diagnóstico do código atual
- `src/services/dispatcher.js#L295-L315`: `listLogs(db, { clientId, category, status, limit })` executa `LIMIT ?` na query SQL antes de aplicar `.filter(...)` em JavaScript. Com >100 registros em `dispatch_logs`, registros mais antigos não retornam mesmo com filtro específico.
- `src/server.js#L217-L224`: `GET /api/logs` lê apenas `clientId`, `category`, `status` e `limit`.
- `public/index.html#L254-L266` e `public/app.js#L277-L283`: apenas `#filter-log-category` e `#filter-log-status` existem na UI.

## Solução escolhida
- Construir `conditions = []` e `params = []` em `listLogs` com placeholders `?` para `l.client_id = ?`, `l.category = ?`, `l.status = ?`, `l.competence = ?`, `l.sent_at >= ?` e `l.sent_at <= ?`.
- Manter compatibilidade total com `getDashboardStats` (`listLogs(db, { limit: 8 })`).
