# Investigation: Envio em Lote no Aviso Avulso

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`

## Estado atual observado no código

1. `app/services/dispatcher.py` (`send_adhoc`, linhas 273–350):
   - Executa o loop `for idx, client in enumerate(targets)` de forma sequencial dentro da requisição HTTP `POST /api/dispatch/adhoc`.
   - Chama `await apply_evolution_batch_delay(active_provider, idx)`, que aplica `8.0`–`15.0` segundos por cliente quando `provider.channel == "evolution_api"` e `provider._client_factory is None`.
   - Para 60 clientes, o tempo total de espera fica entre ~8 e ~15 minutos na mesma conexão HTTP.
2. `public/app.js` (`#adhoc-form`, linhas 1129–1150):
   - Não desabilita o botão `Disparar Agora`, não mostra progresso, não pede confirmação quando `selectedIds.length === 0 && !tag`, e sempre exibe `showToast("Aviso enviado para ${res.sent} cliente(s)!")` mesmo quando `res.sent === 0 && res.failed > 0`.

## Alternativas avaliadas

- **Alternativa A (escolhida):** Tarefa assíncrona em background gerenciada via `app.state.adhoc_job` com endpoints `/api/dispatch/adhoc/start`, `/status` e `/cancel`, mantendo `/api/dispatch/adhoc` síncrono para retrocompatibilidade.
- **Alternativa B (descartada):** Transformar `POST /api/dispatch/adhoc` diretamente em `202 Accepted` — quebraria os testes existentes (`tests_py/test_core.py`, `tests_py/test_receipts.py`, `tests_py/test_retry.py`).
- **Alternativa C (descartada):** Persistir fila em nova tabela SQLite com worker separado — desnecessário para aplicação desktop/local de processo único.
