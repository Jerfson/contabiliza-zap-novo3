# Legacy Impact: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths` liberando `app/**`, `public/**`, `tests_py/**`)

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/services/dispatcher.py` | `dispatcher` (`_reversa_sdd/architecture.md#Camada de Serviços`) | `regra-alterada` | MEDIUM | Substitui o intervalo de `8–15s` por `20–60s` por mensagem + pausa de `300s` a cada `20` envios em `apply_evolution_batch_delay`, aplica em `send_adhoc` e `AdHocJobManager` com `delay_remaining_seconds` e ticks de 1s. |
| `app/services/cert_alerts.py` | `cert_alerts` (`_reversa_sdd/architecture.md#Camada de Serviços`) | `regra-alterada` | LOW | Herda automaticamente a nova cadência de `20–60s` + pausa `300s` a cada `20` envios via `apply_evolution_batch_delay`. |
| `public/app.js` | `frontend` (`_reversa_sdd/architecture.md#Camada de Apresentação`) | `regra-alterada` | LOW | `renderAdHocJobState` passa a exibir contagem regressiva segundo a segundo de `delay_remaining_seconds` nas fases `waiting_next_message` e `pausing_between_blocks`. |
| `tests_py/test_batch_delay.py` | `tests` | `regra-alterada` | LOW | Atualiza suíte de testes para validar `20–60s`, pausa `300s`, `delay_remaining_seconds` e cancelamento cooperativo. |

## Diff conceitual por componente

- **`dispatcher`:** `apply_evolution_batch_delay` passa a sortear inteiro entre `20` e `60` segundos (ou `300` segundos quando `attempted_count % 20 == 0`), executando ticks de 1 segundo com suporte a `cancel_event` e callback `on_tick`. `AdHocJobManager` expõe `delay_remaining_seconds` no snapshot de status.
- **`frontend`:** A aba Aviso Avulso passa a mostrar os segundos restantes da espera/pausa durante o polling de `/api/dispatch/adhoc/status`.

## Preservadas

- **Fallback automático para `LocalWhatsappProvider` (`_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas`):** envios locais (`whatsapp_local`) e testes com `_client_factory` injetado continuam sem espera.
- **Idempotência de disparo por competência e alertas A1 (`_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas`):** preservadas integralmente.
- **Trava de concorrência `409` e cancelamento cooperativo do `AdHocJobManager` (`_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md`):** preservados.

## Modificadas

- **Intervalo aleatório em lote pela Evolution API (`_reversa_sdd/addenda/015-delay-lote-evolution-api.md`):** alterado de `8–15s` sem pausa de bloco para `20–60s` por mensagem + pausa de `300s` a cada `20` envios em todas as rotinas Evolution API.
