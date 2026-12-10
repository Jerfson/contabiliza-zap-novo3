# Roadmap: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos a Cada 20 Envios

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`
> Requirements: `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

A feature atualiza a camada de disparo (`app/services/dispatcher.py` e `app/services/cert_alerts.py`) para adotar a cadência fixa anti-banimento inspirada no `contador-notifica` em todos os envios em lote pela Evolution API: sorteio aleatório entre `20` e `60` segundos por mensagem e pausa estendida de `300` segundos (5 minutos) a cada `20` mensagens enviadas. No fluxo assíncrono do Aviso Avulso (`AdHocJobManager`), as esperas e pausas passam a executar com contagem regressiva segundo a segundo exposta via `delay_remaining_seconds` em `GET /api/dispatch/adhoc/status` e renderizada em tempo real em `public/app.js`, mantendo cancelamento imediato via `cancel_event` e sem alterar o comportamento imediato de `LocalWhatsappProvider` nem de testes com cliente HTTP injetado.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| Preservação de `.reversa/principles.md` | Arquivo `.reversa/principles.md` não existe no projeto; nenhum princípio violado. | respeita |
| Não-regressão do fallback local (`_reversa_sdd/domain.md`) | `LocalWhatsappProvider` e testes com `_client_factory` continuam sem `sleep`. | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Atualizar `apply_evolution_batch_delay` em `app/services/dispatcher.py` para intervalo `20.0–60.0s` e pausa de `300.0s` a cada `20` envios | Centraliza a cadência em uma única função compartilhada por `process_rules_for_date`, `send_adhoc`, `AdHocJobManager` e `cert_alerts.py`. | Duplicar loops de `sleep` em cada serviço; expor campos manuais em Configurações (descartado pelo usuário). | 🟢 |
| D-02 | Contagem regressiva segundo a segundo com `asyncio.wait_for(cancel_event.wait(), timeout=1.0)` e callback opcional `on_tick(remaining)` | Permite atualizar `delay_remaining_seconds` no `AdHocJobManager` em tempo real sem perder cancelamento imediato (<1s). | `asyncio.sleep(delay)` em bloco único (impediria exibir segundos restantes no polling de 1.2s). | 🟢 |
| D-03 | Expor `delay_remaining_seconds: int` no estado do `AdHocJobManager` (`GET /api/dispatch/adhoc/status`) | Contrato retrocompatível com polling existente em `public/app.js`, adicionando apenas um campo inteiro. | Criar endpoint SSE/WebSocket novo (complexidade desnecessária para polling já existente). | 🟢 |
| D-04 | Atualizar `process_rules_for_date`, `process_failed_retries`, `retry_failed_logs` e `cert_alerts.py` para usar a mesma cadência `20–60s` + pausa `300s` a cada `20` envios | Atende ao escopo fechado em `/reversa-clarify` considerando base de ~60 clientes. | Aplicar apenas no Aviso Avulso e manter `8–15s` nas regras automáticas. | 🟢 |

## 4. Premissas

Nenhuma premissa em aberto (`0` marcadores `[DÚVIDA]` restantes em `requirements.md`).

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|---|---|---|---|
| `dispatcher` (`app/services/dispatcher.py`) | `_reversa_sdd/architecture.md#Camada de Serviços` | regra-alterada | Atualiza `apply_evolution_batch_delay` para `20–60s` + pausa de `300s` a cada `20` envios com ticks de 1s, integra em `send_adhoc` e `AdHocJobManager` com `delay_remaining_seconds`. |
| `cert_alerts` (`app/services/cert_alerts.py`) | `_reversa_sdd/architecture.md#Camada de Serviços` | regra-alterada | Passa a herdar a cadência de `20–60s` + pausa de `300s` a cada `20` envios via `apply_evolution_batch_delay`. |
| `AdHocJobManager` status (`app/routers/dispatch.py`) | `_reversa_sdd/disparador/design.md#Interface` | contrato-alterado | `GET /api/dispatch/adhoc/status` passa a incluir `delay_remaining_seconds` (`int`) no payload JSON. |
| `frontend` (`public/app.js`) | `_reversa_sdd/architecture.md#Camada de Apresentação` | regra-alterada | `renderAdHocJobState` exibe contagem regressiva em segundos para `waiting_next_message` e `pausing_between_blocks`. |

## 6. Delta no modelo de dados

- Resumo das mudanças: Nenhuma alteração de schema SQLite ou novas chaves em `app_settings`. A cadência usa constantes fixas (`20–60s` e `300s` a cada `20` envios) e estado em memória no `AdHocJobManager`.
- Detalhe completo em: `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| `GET /api/dispatch/adhoc/status` | HTTP | `_reversa_forward/018-cadencia-lote-20-60s-pausa-5m/interfaces/adhoc-status.md` |

## 8. Plano de migração

n/a — Nenhuma migração de banco de dados ou conversão de dados é necessária.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Duração total de execução de `send_adhoc` síncrono ou `run-rules` com 60 clientes (~45 min) | médio | alto | No Aviso Avulso a UI já usa `/api/dispatch/adhoc/start` em background com cancelamento; documentar no onboarding que lotes longos usam `/start`. |
| Testes unitários existentes em `tests_py/test_batch_delay.py` que validam intervalo `8.0 <= s <= 15.0` e `slept == []` no `send_adhoc` | baixo | alto | Atualizar asserções em `tests_py/test_batch_delay.py` e adicionar testes para pausa de `300s` a cada `20` envios e `delay_remaining_seconds`. |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Suíte `pytest` completa passando sem regressões

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-12-10 | Versão inicial gerada por `/reversa-plan` | reversa |
