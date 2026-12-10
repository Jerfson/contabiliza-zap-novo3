# Adendo: Controle de Recebimento por Competência

- **Identificador da feature:** `011-recebimento-por-competencia`
- **Data:** `2026-11-27`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-27.

## Resumo da entrega

Implementação do controle de recebimento de documentos por par `(cliente, competência)` em `client_receipts`, com aba dedicada **Recebimentos** (filtros, contadores e baixa/reversão) e integração com `process_rules_for_date` para pular automaticamente clientes já recebidos na competência, mantendo `send_adhoc` liberado. Entrega concluída com **9 de 9 ações** finalizadas em `actions.md` e `progress.jsonl` (`16/16` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Modelo de Dados (ERD Embutido)` | `delta-de-dados` | Criação da tabela `client_receipts` com `PRIMARY KEY (client_id, competence)`, `notes` e `received_at`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `componente-novo` | Novo módulo `app/services/receipts.py` e roteador `app/routers/receipts.py` expondo `GET/PUT/DELETE /api/receipts`. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-alterada` | A Regra 5 passa a considerar também `client_receipts`: `process_rules_for_date` pula clientes já recebidos na competência, enquanto `send_adhoc` continua enviando normalmente. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `componente-novo` | A interface passa a contar com a aba **Recebimentos** para acompanhamento mensal e baixa por cliente. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/011-recebimento-por-competencia/regression-watch.md`.

## Fontes

- `_reversa_forward/011-recebimento-por-competencia/legacy-impact.md`
- `_reversa_forward/011-recebimento-por-competencia/regression-watch.md`
- `_reversa_forward/011-recebimento-por-competencia/requirements.md`
- `_reversa_forward/011-recebimento-por-competencia/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
