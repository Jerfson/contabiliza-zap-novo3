# Regression Watch: Conexão QR Code e Webhook 1-Clique da Evolution API

> Identificador: `013-evolution-qrcode-webhook-ui`

## Regras sob vigilância

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/code-analysis.md`, `9. provider` | `connect_instance` cria instância em `404`, `set_webhook` anexa `secret` quando configurado e todas as operações exigem credenciais completas (`400` se ausentes) | `presença` | Chamadas externas executadas sem API Key/URL ou webhook configurado sem `?secret=` |

## Histórico de re-extrações

<!-- Preenchido automaticamente por /reversa quando houver nova extração. -->

## Arquivadas

<!-- Watch items arquivados após confirmação contínua. -->
