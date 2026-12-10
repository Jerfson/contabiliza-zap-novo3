# Data Delta: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`
> Base de referência: `_reversa_sdd/architecture.md#Modelo de Dados (ERD Embutido)`

## 1. Alterações em tabelas existentes

### `app_settings` (sem alteração de DDL)
A tabela `app_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)` permanece estruturalmente idêntica, recebendo novas chaves internas e formato cifrado para valores sensíveis:

| Chave | Formato / Valor | Cifrado com DPAPI? | Finalidade |
|---|---|---|---|
| `evolution_api_key` | `dpapi:v1:<base64>` (ou texto claro em legado antes da migração) | Sim | Chave da Evolution API v2 local gerada automaticamente ou informada pelo usuário |
| `evolution_webhook_secret` | `dpapi:v1:<base64>` | Sim | Segredo de validação do webhook `MESSAGES_UPSERT` |
| `smtp_password` | `dpapi:v1:<base64>` | Sim | Senha do servidor SMTP |
| `local_pg_password` | `dpapi:v1:<base64>` | Sim | Senha aleatória gerada na 1ª execução para o PostgreSQL portátil local |
| `license_token` | `dpapi:v1:<base64>` (ou token JWT/JSON assinado Ed25519) | Opcional (assinado) | Armazena a chave de licença ativada para a máquina |

## 2. Novas tabelas

Nenhuma tabela nova é estritamente necessária no SQLite: o token de licença assinado pode ser persistido em `app_settings` (`key = 'license_token'`), mantendo compatibilidade total com o schema atual e facilitando backup único em `balcao.sqlite`.

## 3. Diretórios de dados no modo Desktop

- **Dados do app (`CONTABILIZAZAP_DATA_DIR`):** `%LOCALAPPDATA%\ContabilizaZap\data\balcao.sqlite`
- **Dados do PostgreSQL portátil:** `%LOCALAPPDATA%\ContabilizaZap\pgsql_data\`
- **Sessões/Logs da Evolution API v2:** `%LOCALAPPDATA%\ContabilizaZap\evolution_data\`
- **Modo desenvolvimento / `pytest`:** Continua usando `./data/balcao.sqlite` ou `:memory:` sem interferir na suíte existente.
