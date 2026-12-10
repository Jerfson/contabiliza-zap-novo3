# Autenticação — Design Técnico

> Design técnico da unit `autenticacao` extraído de `src/services/auth.js`, `src/server.js` e `src/db.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| GET | `/api/auth/status` | Cookie `balcao_session` (opcional) | `{ initialized, authenticated, username }` | 200 |
| POST | `/api/auth/setup` | `{ username, password }` | `{ username, authenticated: true }` + `Set-Cookie` | 201, 400, 409 |
| POST | `/api/auth/login` | `{ username, password }` | `{ username, authenticated: true }` + `Set-Cookie` | 200, 400, 401, 429 |
| POST | `/api/auth/logout` | Cookie `balcao_session` | `{ authenticated: false }` + `Set-Cookie` (`Max-Age=0`) | 200 |
| POST | `/api/auth/change-password` | `{ currentPassword, newPassword }` | `{ ok: true }` | 200, 400, 401, 404 |

| Símbolo | Assinatura | Retorno | Observação |
|---|---|---|---|
| `hashPassword` | `(password: string)` | `string` (`salt:hex`) | `scryptSync` (16 bytes salt, dklen 64) |
| `verifyPassword` | `(password: string, storedHash: string)` | `boolean` | Comparação `timingSafeEqual` |
| `setupInitialUser` | `(db, { username, password })` | `{ userId, username, token, expiresAt }` | Bloqueia se `auth_users` não estiver vazia |
| `login` | `(db, { username, password, clientKey })` | `{ userId, username, token, expiresAt }` | Aplica rate limit por `clientKey` |
| `getSession` | `(db, token)` | `{ token, userId, username, expiresAt } \| null` | Remove sessão expirada automaticamente |
| `changePassword` | `(db, userId, { currentPassword, newPassword })` | `{ ok: true }` | Atualiza `password_hash` e `updated_at` |

## Fluxo Principal
1. O servidor extrai `balcao_session` do header `Cookie` (`src/server.js:100-101`).
2. `getSession(db, token)` consulta `auth_sessions JOIN auth_users`; se `expires_at <= now`, remove o registro e retorna `null` (`src/services/auth.js:157-178`).
3. Em `/api/auth/setup`, `setupInitialUser` valida `username >= 3` e `password >= 8`, gera hash `scrypt` e grava em `auth_users` + `auth_sessions` (`src/services/auth.js:70-101`).
4. Em `/api/auth/login`, `login` verifica `checkRateLimit(clientKey)`, valida o hash e emite nova sessão em `auth_sessions` (`src/services/auth.js:130-155`).

## Fluxos Alternativos
- **Rate limit excedido:** 5 falhas em 15 minutos geram `AppError(..., 429)` sem consultar o banco (`src/services/auth.js:103-114`).
- **Setup repetido:** Se `hasConfiguredUser(db)` for verdadeiro, retorna `409` (`src/services/auth.js:71-73`).
- **Rota protegida sem sessão:** Retorna `401` (`src/server.js:146-148`).

## Dependências
- `node:crypto` — `randomBytes`, `scryptSync`, `timingSafeEqual`.
- `src/db.js` — tabelas `auth_users` e `auth_sessions`.
- `src/services/clients.js` — classe `AppError`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Sessões persistidas em SQLite (`auth_sessions`) | `src/db.js:84-92` | 🟢 |
| Rate limiting em `Map` em memória (`loginAttempts`) | `src/services/auth.js:9` | 🟢 |
| `scrypt` nativo sem dependência externa de bcrypt/argon2 | `src/services/auth.js:11-24` | 🟢 |

## Estado Interno
- `loginAttempts: Map<string, { count: number, firstAttemptAt: number }>` mantido em memória por processo (resetado em reinício do servidor).

## Observabilidade
- Não há emissão explícita de logs de auditoria de login/logout além dos status HTTP retornados.

## Riscos e Lacunas
- 🔴 Rate limit em memória não sobrevive a reinícios nem funciona em múltiplas réplicas.
- 🟡 Não há limpeza periódica automática de sessões expiradas não consultadas em `auth_sessions`.
