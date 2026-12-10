# Investigation: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`

## Referência analisada

- Projeto de referência: `C:\Nova pasta\contador-notifica`
  - `src/backend/features/scheduler/queue.service.ts`:
    - Delay aleatório uniforme entre `20` e `60` segundos por item (`Math.floor(Math.random() * (60 - 20 + 1)) + 20`).
    - Contagem regressiva segundo a segundo (`currentDelayCountdown`) atualizada a cada 1s para exibição no dashboard.
    - Contador de bloco (`batchCount`): ao atingir `20` envios bem-sucedidos, executa pausa de `300` segundos (5 minutos) com contagem regressiva e zera `batchCount`.

## Estado atual no ContabilizaZap

- `app/services/dispatcher.py`:
  - `apply_evolution_batch_delay` atualmente usa `8.0–15.0s` para `process_rules_for_date`, `process_failed_retries`, `retry_failed_logs` e `app/services/cert_alerts.py`.
  - `send_adhoc` e `AdHocJobManager` atualmente não chamam `apply_evolution_batch_delay`.
- `public/app.js`:
  - `renderAdHocJobState` faz polling em `/api/dispatch/adhoc/status` a cada `1200ms` e já exibe `phase` (`sending`, `done`).

## Decisão de adaptação

Unificar a cadência em `apply_evolution_batch_delay` com `20–60s` por mensagem + pausa de `300s` a cada `20` envios, suportando ticks de 1s para atualizar `delay_remaining_seconds` no `AdHocJobManager` e cancelamento cooperativo imediato via `asyncio.Event`.
