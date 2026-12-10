# Actions: Intervalo Aleatório em Envios em Lote na Evolution API

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`
> Roadmap: `_reversa_forward/015-delay-lote-evolution-api/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 3 |
| Paralelizáveis (`[//]`) | 2 |
| Maior cadeia de dependência | 3 |

## Fase 1, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Definir constantes `8.0`–`15.0`s e função `apply_evolution_batch_delay` em `app/services/dispatcher.py` | - | `[//]` | `app/services/dispatcher.py` | 🟢 | `[X]` |
| T002 | Aplicar `apply_evolution_batch_delay` nos loops de `process_rules_for_date` e `send_adhoc` em `app/services/dispatcher.py` | T001 | - | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T003 | Criar testes em `tests_py/test_batch_delay.py` cobrindo 1º envio imediato, espera `8–15`s em lote Evolution API e isenção do modo local | T002 | `[//]` | `tests_py/test_batch_delay.py` | 🟢 | `[X]` |

## Notas de execução

- Todas as 3 ações concluídas com sucesso; `pytest -p no:cacheprovider -v` passou 23/23 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-27 | Todas as 3 ações concluídas por `/reversa-coding` | reversa |
