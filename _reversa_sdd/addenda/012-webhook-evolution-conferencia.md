# Adendo: Webhook Evolution API e Conferência de Recebimentos

- **Identificador da feature:** `012-webhook-evolution-conferencia`
- **Data:** `2026-11-27`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-27.

## Resumo da entrega

Integração do endpoint `POST /api/webhooks/evolution` (autenticado por `evolution_webhook_secret`) para detectar anexos recebidos via Evolution API (`messages.upsert`), movendo clientes ativos na competência atual para o status intermediário `in_review` (`Em conferência`), sem rebaixar entregas já aprovadas. A aba **Recebimentos** passa a oferecer **Aprovar**, **Rejeitar** e **Rejeitar e avisar** (com envio de mensagem pedindo reenvio). Entrega concluída com **10 de 10 ações** finalizadas em `actions.md` e `progress.jsonl` (`18/18` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Modelo de Dados (ERD Embutido)` | `delta-de-dados` | `client_receipts` ganha a coluna `status` (`'received'` ou `'in_review'`) e `app_settings` passa a suportar `evolution_webhook_secret`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada HTTP / API` | `componente-novo` | Novo serviço `app/services/webhook.py` e roteador `app/routers/webhooks.py` expondo `POST /api/webhooks/evolution`, além de `POST /api/receipts/{client_id}/reject`. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-alterada` | Clientes em `in_review` também são pulados pelas regras automáticas até que o analista aprove (`received`) ou rejeite (`pending`). |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-alterada` | A aba **Recebimentos** exibe `Em conferência` e ações de triagem; **Configurações** exibe o campo de token secreto do webhook. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/012-webhook-evolution-conferencia/regression-watch.md`.

## Fontes

- `_reversa_forward/012-webhook-evolution-conferencia/legacy-impact.md`
- `_reversa_forward/012-webhook-evolution-conferencia/regression-watch.md`
- `_reversa_forward/012-webhook-evolution-conferencia/requirements.md`
- `_reversa_forward/012-webhook-evolution-conferencia/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
