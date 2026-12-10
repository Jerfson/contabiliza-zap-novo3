# Adendo: Filtros Completos no Histórico de Envios

- **Identificador da feature:** `007-filtros-historico`
- **Data:** `2026-11-23`
- **Cenário:** `greenfield`

## Vigência

Vigente desde 2026-11-23.

## Resumo da entrega

Conclusão dos filtros da aba **Histórico de Envios** com seleção por cliente, competência (`YYYY-MM`) e período (`from`/`to`), além da refatoração de `listLogs` para aplicar cláusulas `WHERE` parametrizadas em SQL antes do `LIMIT`. Entrega concluída com **5 de 5 ações** finalizadas em `actions.md` e `progress.jsonl`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/prd.md` | `4. Escopo (in)` | `componente-novo` | Histórico passa a oferecer filtros completos por cliente, categoria, status, competência e período na UI e na API, fechando o escopo do PRD. |
| `_reversa_sdd/sdd/reminder-dispatcher.md` | `6.1 Requisitos Principais` | `componente-novo` | `GET /api/logs` e `listLogs` aplicam `WHERE` parametrizado antes do `LIMIT` e suportam `clientId`, `category`, `status`, `competence`, `from` e `to`. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/007-filtros-historico/regression-watch.md`.

## Fontes

- `_reversa_forward/007-filtros-historico/legacy-impact.md`
- `_reversa_forward/007-filtros-historico/regression-watch.md`
- `_reversa_forward/007-filtros-historico/requirements.md`
- `_reversa_forward/007-filtros-historico/progress.jsonl`
- `_reversa_sdd/prd.md`
- `_reversa_sdd/sdd/reminder-dispatcher.md`
