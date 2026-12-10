# Adendo: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos a Cada 20 Envios

- **Identificador da feature:** `018-cadencia-lote-20-60s-pausa-5m`
- **Data:** `2026-12-10`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-12-10.

## Resumo da entrega

Adota a cadência fixa anti-banimento inspirada no `contador-notifica` para todos os envios em lote pela `evolution_api` (Aviso Avulso síncrono e assíncrono, regras automáticas mensais, retries e alertas de Certificado A1): espera aleatória de `20` a `60` segundos por mensagem e pausa estendida de `300` segundos (5 minutos) a cada `20` mensagens enviadas. No `AdHocJobManager`, as esperas executam em ticks de 1 segundo expondo `delay_remaining_seconds` em `GET /api/dispatch/adhoc/status` para contagem regressiva em tempo real na interface, mantendo cancelamento imediato via `cancel_event` e execução sem atraso no modo local (`whatsapp_local`) e testes com `_client_factory`. Entrega concluída com **7 de 7 ações** finalizadas em `actions.md` e `progress.jsonl` (`41` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `regra-alterada` | `apply_evolution_batch_delay` em `app/services/dispatcher.py` passa a aplicar `20–60s` por mensagem e pausa de `300s` a cada `20` envios com ticks de 1s em todos os lotes Evolution API (incluindo `send_adhoc`, `AdHocJobManager`, regras, retries e `app/services/cert_alerts.py`), ver `legacy-impact.md` da feature. |
| `_reversa_sdd/disparador/design.md` | `Interface` | `delta-de-contrato-externo` | `GET /api/dispatch/adhoc/status` passa a retornar `delay_remaining_seconds` (`int`) para contagem regressiva em tempo real durante `waiting_next_message` e `pausing_between_blocks`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-alterada` | `renderAdHocJobState` em `public/app.js` passa a exibir os segundos restantes (`delay_remaining_seconds`) nas fases de espera e pausa de bloco, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-alterada` | A cadência anti-banimento em lote pela Evolution API passa de `8–15s` para `20–60s` por mensagem + pausa de `300s` a cada `20` envios em todas as rotinas, preservando fallback local e idempotência. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/regression-watch.md`.

## Fontes

- `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/legacy-impact.md`
- `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/regression-watch.md`
- `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/requirements.md`
- `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
