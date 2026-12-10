# Adendo: Reenvio e Retry de Falhas no Histórico

- **Identificador da feature:** `010-reenvio-retry-falhas`
- **Data:** `2026-11-27`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-27.

## Resumo da entrega

Implementação do reenvio manual (individual e em lote filtrado) e da retentativa automática horária para registros de `dispatch_logs` com `status = 'falhou'` (`GAP-01`), atualizando o registro original in-place e incrementando `retry_count` (limite automático `retry_count < 3`). Entrega concluída com **9 de 9 ações** finalizadas em `actions.md` e `progress.jsonl` (`13/13` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Modelo de Dados (ERD Embutido)` | `delta-de-dados` | A tabela `dispatch_logs` passa a incluir a coluna `retry_count` (`DEFAULT 0`) e o índice `idx_dispatch_retry` em `(status, retry_count)`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada HTTP / API` | `delta-de-contrato-externo` | A API passa a expor as rotas autenticadas `POST /api/logs/{log_id}/retry` e `POST /api/logs/retry-failed` e o agendador horário passa a chamar `process_failed_retries`. |
| `_reversa_sdd/domain.md` | `Lacunas Identificadas` | `regra-nova` | A lacuna `GAP-01` foi endereçada com reenvio manual individual/lote e retentativa automática horária limitada a `retry_count < 3` para clientes ativos. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-nova` | A aba Histórico de Envios exibe a contagem de tentativas `(Nx)` e botões de **Reenviar** por linha com falha e **Reenviar falhas** para o lote filtrado. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/010-reenvio-retry-falhas/regression-watch.md`.

## Fontes

- `_reversa_forward/010-reenvio-retry-falhas/legacy-impact.md`
- `_reversa_forward/010-reenvio-retry-falhas/regression-watch.md`
- `_reversa_forward/010-reenvio-retry-falhas/requirements.md`
- `_reversa_forward/010-reenvio-retry-falhas/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
- `_reversa_sdd/gaps.md`
