# Investigation: 006-autenticacao-simples

> Feature: Autenticação Simples (Login e Senha)
> Data: `2026-11-23`

## Contexto analisado no código atual
- `src/server.js`: utiliza `node:http` puro com roteamento manual em `createAppServer(db, provider)`. Não há middlewares de terceiros nem parsing de cookies hoje.
- `src/db.js`: utiliza `node:sqlite` (`DatabaseSync`) com `PRAGMA foreign_keys = ON;`.
- `public/app.js`: SPA em vanilla JS que chama `api('/api/...')` via `fetch`. Quando receber HTTP `401`, deve redirecionar a interface para o estado não autenticado (`#auth-view`).

## Alternativas avaliadas para hash e sessão
1. **`node:crypto` (`scryptSync` + `randomBytes` + `timingSafeEqual`)**: nativo no Node.js 24, sem compilação nativa ou pacotes extras, mantém o projeto fiel à restrição de portabilidade do PRD. **Escolhida.**
2. **Cookies `HttpOnly` com tabela `auth_sessions` no SQLite**: evita armazenar segredos em `localStorage` (vulnerável a XSS) e garante revogação imediata no logout. **Escolhida.**
3. **Basic Auth HTTP**: rejeitada por não oferecer tela de login amigável, logout limpo ou setup inicial guiado.

## Padrões aplicáveis
- Formato de cookie: `balcao_session=<token>; HttpOnly; SameSite=Lax; Path=/; Max-Age=86400` (adicionando `; Secure` apenas sob HTTPS).
- Derivação de senha: `salt:hash` usando `scryptSync(password, salt, 64).toString('hex')`.
