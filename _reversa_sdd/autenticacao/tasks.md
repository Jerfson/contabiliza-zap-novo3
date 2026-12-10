# Autenticação — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `autenticacao` com rastreabilidade ao código legado (`src/services/auth.js`, `src/server.js`, `src/db.js`).

## Pré-requisitos
- [ ] Tabelas `auth_users` e `auth_sessions` criadas com índice `idx_auth_sessions_expires` (`src/db.js:76-92`)
- [ ] Classe de erro `AppError(message, statusCode)` disponível

## Tarefas

- [ ] T-01, Implementar hashing e verificação de senha com `scrypt` (`salt:hex`, comparação em tempo constante)
  - Origem no legado: `src/services/auth.js:11-24`
  - Critério de pronto: `verifyPassword` valida senha correta e rejeita incorreta sem erro de tamanho
  - Confiança: 🟢

- [ ] T-02, Implementar `setupInitialUser` com validação de usuário (`>= 3`), senha (`>= 8`) e bloqueio `409` se já configurado
  - Origem no legado: `src/services/auth.js:70-101`
  - Critério de pronto: Cria usuário, grava sessão de 24h e retorna token
  - Confiança: 🟢

- [ ] T-03, Implementar `login` com rate limiting em memória (5 tentativas em 15 minutos -> HTTP `429`)
  - Origem no legado: `src/services/auth.js:103-155`
  - Critério de pronto: 6ª tentativa falha retorna `429`; login válido zera contador
  - Confiança: 🟢

- [ ] T-04, Implementar `getSession`, `logout` e `changePassword`
  - Origem no legado: `src/services/auth.js:157-204`
  - Critério de pronto: Sessão expirada é deletada e retorna `null`; `changePassword` valida senha atual
  - Confiança: 🟢

- [ ] T-05, Expor rotas `/api/auth/*` e guarda global de sessão para `/api/*` com cookie `HttpOnly; SameSite=Lax`
  - Origem no legado: `src/server.js:100-153`
  - Critério de pronto: Rotas protegidas retornam `401` sem cookie válido
  - Confiança: 🟢

## Tarefas de Teste

- [ ] TT-01, Testar fluxo completo setup → status → acesso protegido → change-password → logout → login
- [ ] TT-02, Testar bloqueio `429` após 5 tentativas inválidas de login e `409` em setup duplicado

## Ordem Sugerida
1. `T-01` (hashing) → `T-02` e `T-03` (setup/login) → `T-04` (sessão/troca de senha) → `T-05` (rotas HTTP e guarda).
2. `TT-01` e `TT-02` após `T-05`.

## Lacunas Pendentes (🔴)
- Definir se o rate limiting em memória deve migrar para armazenamento persistente/distribuído na nova stack.
