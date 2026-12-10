# Regression Watch: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`

## Regras sob vigilância

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/gaps.md`, `GAP-01` | Disparos com `status = 'falhou'` permitem reenvio manual individual/lote e retentativa automática horária até `retry_count < 3`, atualizando o registro in-place | `presença` | Ausência de `retry_count` em `dispatch_logs`, ausência das rotas `/api/logs/*/retry` ou ausência de `process_failed_retries` no agendador |

## Histórico de re-extrações

<!-- Preenchido automaticamente por /reversa quando houver nova extração. -->

## Arquivadas

<!-- Watch items arquivados após confirmação contínua. -->
