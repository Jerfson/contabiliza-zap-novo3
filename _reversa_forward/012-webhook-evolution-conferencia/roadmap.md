# Roadmap: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`
> Requirements: `_reversa_forward/012-webhook-evolution-conferencia/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

A feature estende `client_receipts` com a coluna `status` (`in_review` | `received`, padrão `received` para preservar registros existentes da feature `011`) e adiciona a chave `evolution_webhook_secret` em `app_settings` seguindo o mesmo mascaramento de segredos já existente. Um novo serviço `app/services/webhook.py` processa eventos `messages.upsert` da Evolution API: valida o token secreto via `hmac.compare_digest`, filtra mensagens com anexo (`documentMessage`, `imageMessage`, `documentWithCaptionMessage`), ignora `fromMe = true` e grupos, normaliza o remetente com `normalize_whatsapp` e marca o cliente ativo como `in_review` na competência atual (sem rebaixar quem já é `received`). Na aba Recebimentos, o analista vê `Em conferência` e pode **Aprovar**, **Rejeitar** ou **Rejeitar e avisar** (disparando aviso pelo provedor WhatsApp ativo via `dispatch_single_message`).

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Simplicidade e autocontenção (`_reversa_sdd/prd.md#6-restricoes`) | Sem LLM nem fila externa; processamento síncrono e determinístico no SQLite | respeita |
| Segurança de segredos e acesso (`_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas`) | Rota de webhook validada por token secreto em tempo constante; demais rotas mantidas sob `require_session` | respeita |
| Não-regressão de entregas confirmadas | Webhook nunca sobrescreve registro já marcado como `received` | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Adicionar coluna `status TEXT NOT NULL DEFAULT 'received'` em `client_receipts` via migração idempotente `ensure_receipt_status_column` | Mantém compatibilidade imediata com registros criados pela feature `011` sem perder dados | Tabela separada de conferência | 🟢 |
| D-02 | Aceitar token do webhook via header `x-webhook-secret`, `apikey` ou query param `?secret=` com comparação `hmac.compare_digest` | Facilita configuração tanto em Evolution API v2 (headers customizados) quanto em URL de webhook direto | Apenas header fixo; sem autenticação | 🟢 |
| D-03 | `reject_receipt` aceita `notify: bool = False` (opcional) em `DELETE /api/receipts/{client_id}` ou endpoint dedicado `POST /api/receipts/{client_id}/reject` | Mantém `DELETE` simples para reversão e `POST .../reject` explícito para rejeição com opção de aviso | Sobrecarregar `DELETE` com body JSON | 🟢 |
| D-04 | `get_received_client_ids` retorna clientes com `status IN ('received', 'in_review')` para `process_rules_for_date` | Evita cobrança automática enquanto o analista confere o arquivo recém-enviado | Pular apenas `received` | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente: todas as `[DÚVIDA]` foram resolvidas na sessão de `/reversa-clarify` em `2026-11-27`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `db` | `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido` | delta-de-dados | Migração idempotente adiciona `status` em `client_receipts` |
| `settings` | `_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs` | regra-alterada | Adiciona `evolution_webhook_secret` com mascaramento e preservação |
| `receipts` | `_reversa_sdd/addenda/011-recebimento-por-competencia.md` | regra-alterada | Suporta `in_review`, contador `in_review`, filtro, aprovação e `reject_receipt(..., notify)` |
| `webhook` | `_reversa_sdd/architecture.md#visao-geral-arquitetural` | componente-novo | Novo serviço `app/services/webhook.py` e roteador `app/routers/webhooks.py` |
| `frontend` | `_reversa_sdd/code-analysis.md#12-frontend-public` | regra-alterada | Aba Recebimentos exibe `Em conferência` + botões Aprovar/Rejeitar/Rejeitar e avisar; Configurações exibe campo de token do webhook |

## 6. Delta no modelo de dados

- Resumo das mudanças: adição da coluna `status TEXT NOT NULL DEFAULT 'received'` em `client_receipts` e chave `evolution_webhook_secret` em `app_settings`.
- Detalhe completo em: `_reversa_forward/012-webhook-evolution-conferencia/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| Webhook Evolution API & Rejeição | HTTP | `_reversa_forward/012-webhook-evolution-conferencia/interfaces/http-evolution-webhook.md` |

## 8. Plano de migração

1. Executar `ensure_receipt_status_column(conn)` dentro de `open_database()` em `app/core/db.py`.
2. Se `status` não existir em `PRAGMA table_info(client_receipts)`, aplicar `ALTER TABLE client_receipts ADD COLUMN status TEXT NOT NULL DEFAULT 'received';`.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Variação de formato de payload entre versões da Evolution API v2 | médio | média | Suportar `event` (`messages.upsert` / `MESSAGES_UPSERT`), `data` como objeto único ou lista, e `remoteJid` / `remoteJidAlt` |
| Número do WhatsApp com ou sem nono dígito (`55 + DDD + 8/9 dígitos`) | médio | média | Normalizar com `normalize_whatsapp` e buscar correspondência exata ou variação de 9º dígito se necessário |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Suíte `pytest -p no:cacheprovider -v` passando 100% com testes novos cobrindo webhook (anexo, texto ignorado, token inválido, `fromMe`, não rebaixar `received`) e rejeição com/sem aviso

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-plan` | reversa |
