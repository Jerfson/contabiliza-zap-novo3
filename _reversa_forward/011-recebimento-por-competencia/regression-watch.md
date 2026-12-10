# Regression Watch: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`

## Regras sob vigilância

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/domain.md`, `Regras de Negócio Implícitas e Explícitas (Regra 5)` | `process_rules_for_date` pula clientes marcados em `client_receipts` para a competência alvo, enquanto `send_adhoc` continua enviando normalmente | `presença` | Regra automática enviando para cliente marcado em `client_receipts` ou `send_adhoc` bloqueando cliente recebido |

## Histórico de re-extrações

<!-- Preenchido automaticamente por /reversa quando houver nova extração. -->

## Arquivadas

<!-- Watch items arquivados após confirmação contínua. -->
