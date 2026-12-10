# Legacy Impact: Webhook Evolution API e Conferência de Recebimentos

> Data: `2026-11-27`
> Identificador: `012-webhook-evolution-conferencia`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Resumo de arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/core/db.py` | `db` | `delta-de-dados` | MEDIUM | Adiciona coluna `status` (`DEFAULT 'received'`) em `client_receipts` |
| `app/schemas/settings.py` | `settings` | `delta-de-contrato-externo` | LOW | Adiciona `evolution_webhook_secret` em `SettingsUpdate` |
| `app/schemas/receipts.py` | `receipts` | `delta-de-contrato-externo` | LOW | Adiciona `ReceiptRejectRequest` |
| `app/services/settings.py` | `settings` | `regra-alterada` | MEDIUM | Mascaramento e preservação de `evolution_webhook_secret` |
| `app/services/receipts.py` | `receipts` | `regra-alterada` | MEDIUM | Suporte a `in_review`, contador, `mark_in_review_from_webhook` e `reject_receipt` |
| `app/services/webhook.py` | `webhook` | `componente-novo` | MEDIUM | Validação de segredo, filtro de anexos `messages.upsert` e atualização para `in_review` |
| `app/routers/webhooks.py` | `webhook` | `delta-de-contrato-externo` | MEDIUM | Expõe `POST /api/webhooks/evolution` |
| `app/routers/receipts.py` | `receipts` | `delta-de-contrato-externo` | MEDIUM | Expõe `POST /api/receipts/{client_id}/reject` |
| `app/main.py` | `server` | `delta-de-contrato-externo` | LOW | Registra `webhooks.router` |
| `public/index.html` | `frontend` | `regra-alterada` | LOW | Filtro `Em conferência` e campo `evolution_webhook_secret` |
| `public/app.js` | `frontend` | `regra-alterada` | LOW | Ações Aprovar / Rejeitar / Rejeitar e avisar e configuração do token |
| `tests_py/test_webhook_review.py` | `webhook` | `componente-novo` | LOW | Testes do webhook, filtros de anexo, segurança e rejeição com/sem aviso |

## Diff conceitual por componente

- **Webhook (`webhook`):** recebe eventos `messages.upsert`, valida `evolution_webhook_secret` quando configurado, ignora `fromMe`, grupos e texto livre, e marca clientes ativos com anexo como `in_review` sem rebaixar quem já é `received`.
- **Recebimentos (`receipts`):** `in_review` também pausa regras automáticas; na UI o analista pode aprovar ou rejeitar (com ou sem envio de aviso no WhatsApp).

## Preservadas

- Regra 1 (`_reversa_sdd/domain.md`): normalização de WhatsApp mantida e reutilizada na identificação de remetentes.
- Regra de mascaramento (`_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs`): `evolution_webhook_secret` nunca é exposto em claro em `GET /api/settings`.

## Modificadas

- `client_receipts` (feature `011`): passa a distinguir `in_review` de `received`.
