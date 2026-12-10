# Interface HTTP: Autenticação (`/api/auth/*` e proteção de `/api/*`)

## Endpoints públicos de autenticação

### `GET /api/auth/status`
- **200 OK:** `{ "initialized": boolean, "authenticated": boolean, "username": string | null }`

### `POST /api/auth/setup`
- **Request:** `{ "username": string, "password": string }` (mínimo 8 caracteres na senha)
- **201 Created:** `{ "username": string, "authenticated": true }` + `Set-Cookie: balcao_session=...; HttpOnly; SameSite=Lax; Path=/; Max-Age=86400`
- **400 Bad Request:** usuário vazio ou senha menor que 8 caracteres.
- **409 Conflict:** já existe usuário configurado.

### `POST /api/auth/login`
- **Request:** `{ "username": string, "password": string }`
- **200 OK:** `{ "username": string, "authenticated": true }` + `Set-Cookie: balcao_session=...`
- **401 Unauthorized:** `{ "error": "Usuário ou senha inválidos." }`
- **429 Too Many Requests:** após 5 falhas consecutivas em 15 minutos (`{ "error": "Muitas tentativas inválidas. Tente novamente em alguns minutos." }`).

### `POST /api/auth/logout`
- **200 OK:** `{ "authenticated": false }` + `Set-Cookie: balcao_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0`

## Endpoints protegidos

### `POST /api/auth/change-password`
- Requer sessão válida (cookie `balcao_session`).
- **Request:** `{ "currentPassword": string, "newPassword": string }`
- **200 OK:** `{ "updated": true }`
- **400 Bad Request:** senha atual incorreta ou nova senha menor que 8 caracteres.

### Demais rotas `/api/*`
- Qualquer requisição para `/api/*` fora dos 4 endpoints públicos acima sem cookie `balcao_session` válido retorna **401 Unauthorized** (`{ "error": "Sessão expirada ou não autenticada." }`).
