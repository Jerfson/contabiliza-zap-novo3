# Legacy Impact: 006-autenticacao-simples

> Feature greenfield, sem legado pré-existente. Âncora: `prd.md` + specs SDD.
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/db.js` | `prd.md#6` | `componente-novo` | MEDIUM | Criação das tabelas `auth_users` e `auth_sessions` |
| `src/services/auth.js` | `prd.md#6` | `componente-novo` | HIGH | Serviço de autenticação (`scryptSync`, sessões 24h, setup inicial único, rate limit 429, troca de senha) |
| `tests/auth.test.js` | `prd.md#6` | `componente-novo` | LOW | Cobertura automatizada de setup, bloqueio 401, login, logout, rate limit e expiração |
| `src/server.js` | `reminder-dispatcher` | `componente-novo` | HIGH | Rotas `/api/auth/*` e guard de sessão `HttpOnly` para `/api/*` |
| `public/index.html` | `client-management` | `componente-novo` | MEDIUM | Tela `#auth-view` (Setup/Login), botão "Sair" e formulário de troca de senha |
| `public/styles.css` | `client-management` | `componente-novo` | LOW | Estilos da tela de autenticação e rodapé da sidebar |
| `public/app.js` | `client-management` | `componente-novo` | MEDIUM | Fluxo de autenticação no frontend e tratamento global de HTTP 401 |

## Preservadas

- N/A (cenário greenfield).

## Modificadas

- N/A (cenário greenfield).
