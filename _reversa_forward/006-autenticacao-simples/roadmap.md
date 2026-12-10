# Roadmap: Autenticação Simples (Login e Senha)

> Identificador: `006-autenticacao-simples`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/006-autenticacao-simples/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Adicionar uma camada de autenticação local autocontida usando exclusivamente módulos nativos do Node.js (`node:crypto` + `node:sqlite`), sem dependências externas. O sistema passa a persistir uma única conta administrativa em `auth_users` e sessões em `auth_sessions`, exigindo setup inicial no primeiro acesso quando a tabela estiver vazia e protegendo todas as rotas `/api/*` (exceto `/api/auth/status`, `/api/auth/setup`, `/api/auth/login` e `/api/auth/logout`) via cookie `HttpOnly; SameSite=Lax`. A interface web exibe a tela de Setup/Login antes de liberar o painel e inclui botão "Sair" na sidebar e troca de senha na aba Configurações.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Portabilidade local (`_reversa_sdd/prd.md#6`) | Usa apenas `node:crypto` (`scryptSync`, `timingSafeEqual`, `randomBytes`) e SQLite local, sem serviços externos | respeita |
| Segurança sem exposição pública (`_reversa_sdd/prd.md#6`) | Protege todas as rotas de dados e credenciais (`app_settings`) atrás de sessão `HttpOnly` | respeita |

*(Nenhum arquivo `.reversa/principles.md` encontrado no projeto.)*

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Hash de senha com `crypto.scryptSync` + salt aleatório de 16 bytes e comparação via `timingSafeEqual` | Nativo no Node.js 24+, resistente a rainbow tables e timing attacks sem instalar `bcrypt` | `SHA-256` puro (fraco para senhas), `bcrypt`/`argon2` (dependência nativa externa) | 🟢 |
| D-02 | Sessões persistidas em `auth_sessions` no SQLite com token aleatório de 32 bytes em cookie `HttpOnly; SameSite=Lax` | Sobrevive a reinícios do servidor, permite logout imediato e evita exposição de token em `localStorage` | JWT stateless (dificulta revogação imediata no logout), sessão apenas em memória (perde login ao reiniciar) | 🟢 |
| D-03 | Rate limiting em memória por IP/chave (`Map` com janela deslizante de 15 min e máximo de 5 falhas) no login | Simples, rápido e suficiente para proteção contra força bruta em servidor local/VPS | Tabela extra de tentativas no SQLite ou Redis externo | 🟡 |
| D-04 | Middleware/guard centralizado em `src/server.js` para `/api/*` mantendo estáticos (`/` e `/app.js`) públicos | A SPA carrega normalmente, consulta `GET /api/auth/status` e decide entre Setup, Login ou Dashboard | Renderização server-side (SSR) separada | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente: todas as `[DÚVIDA]` foram resolvidas via `/reversa-clarify`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `auth` (novo módulo) | `_reversa_sdd/prd.md#6. Restrições` | `componente-novo` | Novo serviço `src/services/auth.js` com setup inicial, login, rate limit, sessão e troca de senha |
| `http-server` (`src/server.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `contrato-alterado` | Adiciona `/api/auth/*` e bloqueia demais rotas `/api/*` sem cookie de sessão válido (HTTP 401) |
| `web-ui` (`public/index.html`, `public/app.js`) | `_reversa_sdd/sdd/client-management.md#6` | `regra-alterada` | Adiciona tela de Setup Inicial / Login, botão "Sair" e formulário de alteração de senha em Configurações |

## 6. Delta no modelo de dados

- Resumo das mudanças: criação das tabelas `auth_users` (credencial única administrativa) e `auth_sessions` (tokens de sessão com expiração de 24h).
- Detalhe completo em: `_reversa_forward/006-autenticacao-simples/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| API de Autenticação e Proteção de Rotas | HTTP | `_reversa_forward/006-autenticacao-simples/interfaces/auth-api.md` |

## 8. Plano de migração

1. Ao iniciar o servidor com banco existente, `openDatabase()` executa `CREATE TABLE IF NOT EXISTS auth_users` e `CREATE TABLE IF NOT EXISTS auth_sessions` de forma idempotente.
2. Como não há usuário cadastrado inicialmente, o primeiro acesso à interface web exibirá a tela de **Configuração Inicial** para definir o usuário e senha do escritório.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Usuário esquecer a senha única cadastrada | médio | média | Documentar comando/reset simples no SQLite ou variável opcional de emergência no `onboarding.md` |
| Testes existentes que chamam `createAppServer()` sem cookie passarem a receber HTTP 401 | alto | alta | Verificar `tests/*.test.js` durante o coding: os testes atuais testam os serviços diretamente (não HTTP), mas quaisquer chamadas HTTP futuras devem autenticar |
| Cookie `Secure` bloquear login em `http://localhost` ou IP local | alto | média | Só adicionar flag `Secure` quando a requisição vier por HTTPS (`x-forwarded-proto === 'https'` ou `req.socket.encrypted`) |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `tests/auth.test.js` cobrindo setup inicial, bloqueio 401, login, rate limit 429, logout, expiração e troca de senha passando
- [ ] `npm test` passando integralmente sem regressões
- [ ] `regression-watch.md` gerado

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
