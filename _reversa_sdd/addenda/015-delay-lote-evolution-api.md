# Adendo: Intervalo Aleatório em Envios em Lote na Evolution API

- **Identificador da feature:** `015-delay-lote-evolution-api`
- **Data:** `2026-11-27`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-27.

## Resumo da entrega

Inclusão de pausa assíncrona aleatória entre `8.0` e `15.0` segundos (`apply_evolution_batch_delay`) entre disparos consecutivos em lote pela `evolution_api` em `process_rules_for_date` e `send_adhoc`, mantendo o 1º envio imediato e sem afetar `LocalWhatsappProvider` nem execuções com cliente HTTP injetado em testes. Entrega concluída com **3 de 3 ações** finalizadas em `actions.md` e `progress.jsonl` (`23/23` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `regra-nova` | `app/services/dispatcher.py` passa a aplicar `apply_evolution_batch_delay` (`8.0`–`15.0`s) entre envios em lote pela Evolution API em `process_rules_for_date` e `send_adhoc`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-nova` | Disparos em lote pela Evolution API agora respeitam intervalo aleatório de `8` a `15` segundos a partir do 2º destinatário, preservando fallback local e idempotência. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/015-delay-lote-evolution-api/regression-watch.md`.

## Fontes

- `_reversa_forward/015-delay-lote-evolution-api/legacy-impact.md`
- `_reversa_forward/015-delay-lote-evolution-api/regression-watch.md`
- `_reversa_forward/015-delay-lote-evolution-api/requirements.md`
- `_reversa_forward/015-delay-lote-evolution-api/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
