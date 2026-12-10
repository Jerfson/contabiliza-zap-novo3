# Actions: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos a Cada 20 Envios

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`
> Roadmap: `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 7 |
| Paralelizáveis (`[//]`) | 3 |
| Maior cadeia de dependência | 5 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Atualizar constantes de cadência (`20.0–60.0s`, bloco de `20` envios, pausa de `300.0s`) em `app/services/dispatcher.py` | - | - | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T002 | Atualizar e expandir `tests_py/test_batch_delay.py` cobrindo `20–60s`, pausa de `300s` a cada `20` envios, `send_adhoc`, regras, alertas A1 e `delay_remaining_seconds` | T001 | `[//]` | `tests_py/test_batch_delay.py` | 🟢 | `[X]` |

## Fase 3, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Atualizar `apply_evolution_batch_delay` com `20–60s`, pausa de `300s` a cada `20` envios, ticks de 1s via `on_tick` e cancelamento cooperativo | T001 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |
| T004 | Integrar `apply_evolution_batch_delay` em `send_adhoc` e `AdHocJobManager` expondo `delay_remaining_seconds` em tempo real | T003 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T005 | Garantir que `process_rules_for_date`, `process_failed_retries`, `retry_failed_logs` e `app/services/cert_alerts.py` utilizem a cadência `20–60s` + pausa `300s` a cada `20` envios | T003 | `[//]` | `app/services/cert_alerts.py` | 🟢 | `[X]` |
| T006 | Atualizar `renderAdHocJobState` em `public/app.js` para exibir contagem regressiva segundo a segundo de `delay_remaining_seconds` nas fases de espera e pausa de bloco | T004 | `[//]` | `public/app.js` | 🟢 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T007 | Executar `pytest -q tests_py` completo validando todos os testes novos e existentes sem regressão | T002, T004, T005, T006 | - | `tests_py/test_batch_delay.py` | 🟢 | `[X]` |

## Notas de execução

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-12-10 | Versão inicial gerada por `/reversa-to-do` | reversa |
