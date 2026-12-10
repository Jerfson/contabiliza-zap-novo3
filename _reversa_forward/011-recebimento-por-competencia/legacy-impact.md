# Legacy Impact: Controle de Recebimento por Competência

> Data: `2026-11-27`
> Identificador: `011-recebimento-por-competencia`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Resumo de arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/core/db.py` | `db` | `delta-de-dados` | MEDIUM | Cria tabela `client_receipts` com `PRIMARY KEY (client_id, competence)` |
| `app/schemas/receipts.py` | `receipts` | `componente-novo` | LOW | Schema `ReceiptMarkRequest` para marcação de recebimento |
| `app/services/receipts.py` | `receipts` | `componente-novo` | MEDIUM | Serviço de listagem, marcação idempotente e reversão de recebimentos por competência |
| `app/services/dispatcher.py` | `dispatcher` | `regra-alterada` | MEDIUM | `process_rules_for_date` pula clientes já marcados como recebidos na competência |
| `app/routers/receipts.py` | `receipts` | `delta-de-contrato-externo` | MEDIUM | Endpoints autenticados `GET/PUT/DELETE /api/receipts` |
| `app/main.py` | `server` | `delta-de-contrato-externo` | LOW | Registra `receipts.router` na aplicação FastAPI |
| `public/index.html` | `frontend` | `componente-novo` | LOW | Adiciona navegação e painel da aba **Recebimentos** |
| `public/app.js` | `frontend` | `componente-novo` | LOW | Carregamento, filtros, contadores e botões de baixa/reversão na aba **Recebimentos** |
| `tests_py/test_receipts.py` | `receipts` | `componente-novo` | LOW | 3 testes cobrindo CRUD, filtros, skip em regras, avulso e validações |

## Diff conceitual por componente

- **Persistência (`db`):** nova tabela `client_receipts` isolada com chave primária composta `(client_id, competence)`.
- **Recebimentos (`receipts`):** listagem em junção única com `clients`, marcação idempotente via upsert e reversão via `DELETE`.
- **Disparador (`dispatcher`):** `process_rules_for_date` verifica `get_received_client_ids(db, comp_key)` e contabiliza em `skipped` quem já entregou; `send_adhoc` não é bloqueado.

## Preservadas

- Regra 2 (`_reversa_sdd/domain.md`): clientes inativos continuam excluídos das regras automáticas e da listagem de recebimentos ativos.
- Regra 5 (`_reversa_sdd/domain.md`): idempotência de `dispatch_logs` por `(rule_id, client_id, competence, status = 'enviado')` mantida integralmente.
- Regra 10 (`_reversa_sdd/domain.md`): novas rotas protegidas por `require_session`.

## Modificadas

- Regra 5 (`_reversa_sdd/domain.md`): além de checar `dispatch_logs` com `status = 'enviado'`, `process_rules_for_date` passa a pular clientes com registro em `client_receipts` na mesma competência.
