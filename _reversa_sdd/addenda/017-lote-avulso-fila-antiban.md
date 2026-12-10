# Adendo: Envio em Lote no Aviso Avulso com Fila e Proteção Anti-Banimento

- **Identificador da feature:** `017-lote-avulso-fila-antiban`
- **Data:** `2026-12-10`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-12-10.

## Resumo da entrega

Transforma o disparo de Aviso Avulso na interface em um processamento assíncrono em segundo plano (`AdHocJobManager` com `/api/dispatch/adhoc/start`, `/status` e `/cancel`), mantendo `POST /api/dispatch/adhoc` síncrono para compatibilidade. Inclui trava de concorrência (`409`), barra de progresso e botão de cancelamento na UI, confirmação explícita antes de disparo global sem filtros, toast fiel em falhas e pausa estendida configurável entre blocos (`adhoc_batch_size`, `adhoc_block_pause_min_seconds`, `adhoc_block_pause_max_seconds`) para reduzir risco de banimento na Evolution API. Entrega concluída com **9 de 9 ações** finalizadas em `actions.md` e `progress.jsonl` (`58` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `regra-alterada` | `app/services/dispatcher.py` passa a incluir `AdHocJobManager` assíncrono e pausa estendida configurável entre blocos em `apply_evolution_batch_delay`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/disparador/design.md` | `Interface` | `delta-de-contrato-externo` | `app/routers/dispatch.py` expõe `/api/dispatch/adhoc/start`, `/api/dispatch/adhoc/status` e `/api/dispatch/adhoc/cancel` além do `/api/dispatch/adhoc` síncrono, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/configuracoes/design.md` | `Interface` | `regra-nova` | `app/services/settings.py` e `app/schemas/settings.py` passam a aceitar e validar `adhoc_batch_size`, `adhoc_block_pause_min_seconds` e `adhoc_block_pause_max_seconds`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-alterada` | Lotes avulsos pela `evolution_api` agora aplicam pausa estendida entre blocos configurável e permitem apenas 1 lote avulso ativo por vez (`409` em concorrência), ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-alterada` | A aba Aviso Avulso (`public/index.html`, `public/app.js`) opera via polling de progresso, trava o botão durante execução, exige confirmação para envio global e exibe toast de erro quando `sent == 0`, ver `legacy-impact.md` da feature. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/017-lote-avulso-fila-antiban/regression-watch.md`.

## Fontes

- `_reversa_forward/017-lote-avulso-fila-antiban/legacy-impact.md`
- `_reversa_forward/017-lote-avulso-fila-antiban/regression-watch.md`
- `_reversa_forward/017-lote-avulso-fila-antiban/requirements.md`
- `_reversa_forward/017-lote-avulso-fila-antiban/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
