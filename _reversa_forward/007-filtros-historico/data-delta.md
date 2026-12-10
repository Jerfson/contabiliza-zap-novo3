# Data Delta: 007-filtros-historico

> Feature: Filtros Completos no Histórico de Envios
> Data: `2026-11-23`

## Alterações de schema
- Nenhuma tabela ou coluna adicionada ou removida.

## Alterações de consulta (`dispatch_logs`)
- `listLogs` passa a aplicar `WHERE` parametrizado sobre `l.client_id`, `l.category`, `l.status`, `l.competence` e `l.sent_at` antes do `ORDER BY l.id DESC LIMIT ?`.
