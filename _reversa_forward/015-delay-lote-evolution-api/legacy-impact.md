# Legacy Impact: Intervalo Aleatório em Envios em Lote na Evolution API

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/services/dispatcher.py` | Disparador (`process_rules_for_date`, `send_adhoc`) | `regra-nova` | MEDIUM | Adiciona `apply_evolution_batch_delay` com pausa assíncrona aleatória de `8.0` a `15.0`s entre envios consecutivos pela Evolution API real. |
| `tests_py/test_batch_delay.py` | Testes | `componente-novo` | LOW | Valida 1º envio sem espera, pausa `8–15`s em lotes de regras e avulsos na Evolution API, e isenção do modo local. |

## Diff conceitual por componente

- **Disparador (`app/services/dispatcher.py`):** O 1º envio de cada lote sai imediatamente; do 2º envio em diante, quando o provedor ativo é `evolution_api` sem `_client_factory` de teste, aguarda `random.uniform(8.0, 15.0)` segundos via `asyncio.sleep`.

## Preservadas

- Regra 5 e Regra 9 de `_reversa_sdd/domain.md` (idempotência por competência e fallback local `wa.me`) continuam intactas.

## Modificadas

- `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas`: envios em lote pela Evolution API passam a respeitar cadência aleatória de `8` a `15` segundos entre destinatários.
