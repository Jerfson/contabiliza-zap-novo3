# Regression Watch: Intervalo Aleatório em Envios em Lote na Evolution API

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`

## Watch Principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` | Lotes em `process_rules_for_date` e `send_adhoc` aplicam espera aleatória de `8` a `15` segundos entre mensagens consecutivas na `evolution_api`, sem atrasar `whatsapp_local` | `presença` | Remoção de `apply_evolution_batch_delay` dos loops em `dispatcher.py` |

## Observações

- Coberto por `tests_py/test_batch_delay.py` com mock de `asyncio.sleep`.

## Histórico de re-extrações

_(A preencher pelo `/reversa` em futuras re-extrações.)_

## Arquivadas

_(Nenhuma regra arquivada.)_
