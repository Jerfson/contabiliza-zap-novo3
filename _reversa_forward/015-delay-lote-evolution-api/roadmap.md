# Roadmap: Intervalo Aleatório em Envios em Lote na Evolution API

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`
> Requirements: `_reversa_forward/015-delay-lote-evolution-api/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Centralizaremos a cadência de envio em lote em uma função assíncrona `apply_evolution_batch_delay(provider, attempted_count)` em `app/services/dispatcher.py`, aplicando `asyncio.sleep(random.uniform(8.0, 15.0))` apenas quando `attempted_count > 0`, `provider.channel == "evolution_api"` e `provider._client_factory is None` (garantindo que testes com cliente HTTP injetado e o provedor local `wa.me` continuem instantâneos). Tanto `process_rules_for_date` quanto `send_adhoc` chamarão essa função antes de cada disparo em lote.

## 2. Princípios aplicados

N/A — não há `.reversa/principles.md` ativo no projeto; mantida a simplicidade sem filas externas nem bloqueio síncrono de event loop.

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Pausa assíncrona (`asyncio.sleep`) aleatória entre `8.0` e `15.0` segundos | Não bloqueia outras requisições da interface FastAPI enquanto o lote de ~60 clientes roda em segundo plano | `time.sleep` (travaria o event loop); intervalo fixo (padrão previsível para anti-spam) | 🟢 |
| D-02 | Aplicar apenas em `evolution_api` sem `_client_factory` injetado | Protege o número em produção sem atrasar `LocalWhatsappProvider` nem os testes existentes | Delay em todos os provedores (atrasaria geração de links `wa.me` e suíte `pytest`) | 🟢 |

## 4. Premissas

Nenhuma `[DÚVIDA]` aberta em `requirements.md`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| Disparador (`app/services/dispatcher.py`) | `_reversa_sdd/architecture.md#Camada de Serviços` | regra-nova | Adiciona `apply_evolution_batch_delay` nos loops de `process_rules_for_date` e `send_adhoc`. |

## 6. Delta no modelo de dados

- Resumo das mudanças: Nenhuma alteração no schema SQLite.
- Detalhe completo em: `_reversa_forward/015-delay-lote-evolution-api/data-delta.md`

## 7. Delta de contratos externos

Nenhum contrato externo (HTTP/webhook) alterado.

## 8. Plano de migração

n/a

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Requisição manual `POST /api/dispatch/run-rules` ou `adhoc` com 60 clientes demorar ~11 minutos | médio | média | Documentar que disparos automáticos rodam em background no `_scheduler_loop` sem travar a UI |
| Mudança de intervalo em futuros ajustes | baixo | baixa | Constantes `EVOLUTION_BATCH_DELAY_MIN_SECONDS` e `EVOLUTION_BATCH_DELAY_MAX_SECONDS` centralizadas no topo de `dispatcher.py` |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `pytest -p no:cacheprovider -v` passando 100% (incluindo testes unitários do delay `8–15s`)
- [ ] `regression-watch.md` gerado
- [ ] Adendo sincronizado com `/reversa-sync`

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-plan` | reversa |
