# Actions: Autenticação Simples (Login e Senha)

> Identificador: `006-autenticacao-simples`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/006-autenticacao-simples/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 7 |
| Paralelizáveis (`[//]`) | 3 |
| Maior cadeia de dependência | 5 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Criar tabelas `auth_users` e `auth_sessions` (com índice `idx_auth_sessions_expires`) em `src/db.js` | - | `[//]` | `src/db.js` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T002 | Criar `src/services/auth.js` com hash `scryptSync`/`timingSafeEqual`, setup inicial (`409` se já existir), login com rate limit (`429`), sessão 24h, logout e troca de senha | T001 | - | `src/services/auth.js` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Criar `tests/auth.test.js` cobrindo setup inicial, bloqueio `401`, login, rate limit `429`, logout, expiração e troca de senha via HTTP | T002 | `[//]` | `tests/auth.test.js` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Adicionar endpoints `/api/auth/*` e guard de sessão `HttpOnly` nas demais rotas `/api/*` em `src/server.js` | T002 | - | `src/server.js` | 🟢 | `[X]` |
| T005 | Adicionar tela de Setup Inicial / Login (`#auth-view`), botão "Sair" na sidebar e formulário de alteração de senha em `public/index.html` | T004 | - | `public/index.html` | 🟡 | `[X]` |
| T006 | Adicionar estilos da tela de autenticação em `public/styles.css` | T005 | `[//]` | `public/styles.css` | 🟡 | `[X]` |
| T007 | Implementar fluxo de auth (`status`, `setup`, `login`, `logout`, `change-password`) e interceptação global de HTTP `401` em `public/app.js` | T005 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 7 ações concluídas com sucesso; `npm test` passou 18/18 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 7 ações concluídas por `/reversa-coding` | reversa |
