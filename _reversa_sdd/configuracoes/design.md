# Configurações — Design Técnico

> Design técnico da unit `configuracoes` extraído de `src/services/settings.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| GET | `/api/settings` | - | `PublicSettings` | 200, 401 |
| PUT | `/api/settings` | Campos parciais de `Settings` | `PublicSettings` | 200, 400, 401 |

## Fluxo Principal
1. `getRawSettings` lê todas as linhas de `app_settings` (`key -> value`) e aplica defaults e sanitizações (`rstrip('/')` em `evolution_url`).
2. `updateSettings` valida `provider_mode`, `smtp_port`, `smtp_secure` e `cert_auto_milestones`, mescla segredos e executa `INSERT ... ON CONFLICT(key) DO UPDATE`.
3. Retorna `getPublicSettings(db)`.

## Fluxos Alternativos
- **Marcos A1 inválidos ou porta fora de 1–65535:** Lança `AppError(..., 400)`.

## Dependências
- `src/db.js` — tabela `app_settings`.
- `src/services/clients.js` — `AppError`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Armazenamento chave-valor em `app_settings` com upsert SQLite | `src/services/settings.js:115-133` | 🟢 |

## Estado Interno
- Persistido na tabela `app_settings` (13 chaves).

## Observabilidade
- Validações retornam mensagens descritivas em `400`.

## Riscos e Lacunas
- 🟡 Segredos (`evolution_api_key`, `smtp_password`) são armazenados sem criptografia em repouso no SQLite.
