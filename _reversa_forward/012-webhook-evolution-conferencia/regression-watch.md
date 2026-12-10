# Regression Watch: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`

## Regras sob vigilância

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/code-analysis.md`, `11. settings` | `evolution_webhook_secret` é mascarado em `GET /api/settings` e preservado quando omitido em `PUT /api/settings` | `presença` | Exposição do segredo em texto claro na resposta pública |
| W002 | `_reversa_forward/011-recebimento-por-competencia/requirements.md`, `RN-04` | Webhook marca apenas anexos de clientes ativos como `in_review` sem rebaixar `received`, e `in_review` pausa regras automáticas | `presença` | Webhook rebaixando `received` para `in_review` ou marcando texto livre |

## Histórico de re-extrações

<!-- Preenchido automaticamente por /reversa quando houver nova extração. -->

## Arquivadas

<!-- Watch items arquivados após confirmação contínua. -->
