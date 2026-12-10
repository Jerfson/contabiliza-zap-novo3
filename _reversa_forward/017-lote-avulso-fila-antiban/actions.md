# Actions: Envio em Lote no Aviso Avulso com Fila e Proteção Anti-Banimento

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`
> Roadmap: `_reversa_forward/017-lote-avulso-fila-antiban/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 9 |
| Paralelizáveis (`[//]`) | 3 |
| Maior cadeia de dependência | 7 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Adicionar `adhoc_batch_size`, `adhoc_block_pause_min_seconds` e `adhoc_block_pause_max_seconds` em `SettingsUpdate` | - | `[//]` | `app/schemas/settings.py` | 🟢 | `[X]` |
| T002 | Ler, validar (`min <= max`, limites) e persistir as 3 chaves de cadência em `get_raw_settings`, `get_public_settings` e `update_settings` | T001 | - | `app/services/settings.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Criar `tests_py/test_adhoc_batch.py` cobrindo pausa entre blocos configurável, `/adhoc/start`, `/status`, `/cancel`, conflito `409` e validação de settings | T002 | `[//]` | `tests_py/test_adhoc_batch.py` | 🟢 | `[X]` |

## Fase 3, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Estender `apply_evolution_batch_delay` em `app/services/dispatcher.py` com pausa estendida configurável entre blocos para `evolution_api` | T002 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |
| T005 | Implementar `AdHocJobManager` em `app/services/dispatcher.py` com execução em background, status em tempo real, trava `409` e cancelamento cooperativo | T004 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T006 | Expor `POST /api/dispatch/adhoc/start`, `GET /api/dispatch/adhoc/status` e `POST /api/dispatch/adhoc/cancel` em `app/routers/dispatch.py` | T005 | - | `app/routers/dispatch.py` | 🟢 | `[X]` |
| T007 | Adicionar campos de bloco/pausa na aba Configurações e barra de progresso + botão **Cancelar Envio** na aba Aviso Avulso | T002 | `[//]` | `public/index.html` | 🟡 | `[X]` |
| T008 | Atualizar `public/app.js` para iniciar lote via `/adhoc/start`, fazer polling de `/status`, cancelar via `/cancel`, travar botão, confirmar envio global e corrigir toast de erro | T006, T007 | - | `public/app.js` | 🟡 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T009 | Executar `pytest` completo validando todos os testes novos e existentes sem regressão | T003, T008 | - | `tests_py/test_adhoc_batch.py` | 🟢 | `[X]` |

## Notas de execução

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-12-10 | Versão inicial gerada por `/reversa-to-do` | reversa |
