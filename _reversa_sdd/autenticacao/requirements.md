# Autenticação

> Especificação funcional da unit `autenticacao` extraída do código legado (`src/services/auth.js`, `src/server.js`).

## Visão Geral
Controla o acesso administrativo único ao ContabilizaZap por meio de cadastro inicial (setup), login com senha protegida por `scrypt`, sessões persistidas em SQLite via cookie `HttpOnly` e proteção de todas as rotas `/api/*`.

## Responsabilidades
- Verificar se já existe usuário administrativo configurado (`initialized`) e se a sessão atual é válida (`authenticated`).
- Permitir o cadastro inicial do administrador único quando não há usuários cadastrados.
- Autenticar o administrador com rate limiting contra força bruta e emitir cookie de sessão.
- Permitir troca de senha para o usuário autenticado e encerramento de sessão (`logout`).
- Bloquear acesso a todas as rotas `/api/*` protegidas quando não houver sessão válida (`401`).

## Regras de Negócio
- O sistema suporta apenas 1 conta administrativa; tentativas de novo `/api/auth/setup` retornam `409`. 🟢
- `username` deve ter no mínimo 3 caracteres e `password` (ou `newPassword`) no mínimo 8 caracteres. 🟢
- Após 5 tentativas de login inválidas em uma janela de 15 minutos para o mesmo `clientKey`, novas tentativas retornam HTTP `429`. 🟢
- Sessões expiram após 24 horas (`SESSION_TTL_SECONDS = 86400`); sessões expiradas são removidas ao serem consultadas. 🟢
- Cookies são emitidos com `HttpOnly; SameSite=Lax; Path=/` e `Secure` quando a requisição for HTTPS (`X-Forwarded-Proto: https` ou socket criptografado). 🟢
- Não há proteção CSRF explícita por token além de `SameSite=Lax`. 🔴

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Consultar status de inicialização e autenticação | Must | `GET /api/auth/status` retorna `{ initialized, authenticated, username }` |
| RF-02 | Cadastrar usuário administrativo inicial | Must | `POST /api/auth/setup` cria usuário, abre sessão e define cookie `balcao_session` (`201`) |
| RF-03 | Autenticar usuário com rate limiting | Must | `POST /api/auth/login` valida credenciais, zera tentativas em sucesso (`200`) ou retorna `401`/`429` |
| RF-04 | Encerrar sessão ativa | Must | `POST /api/auth/logout` remove token de `auth_sessions` e limpa cookie (`Max-Age=0`) |
| RF-05 | Alterar senha do administrador autenticado | Should | `POST /api/auth/change-password` valida senha atual e grava novo hash `scrypt` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Segurança | Hash de senha com `scrypt` (salt 16 bytes, keylen 64) e comparação `timingSafeEqual` | `src/services/auth.js:11-24` | 🟢 |
| Segurança | Cookie `HttpOnly` e `SameSite=Lax` (`Secure` em HTTPS) | `src/services/auth.js:39-49` | 🟢 |
| Segurança | Guarda global de sessão para `/api/*` | `src/server.js:146-148` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado que nenhum usuário administrativo foi cadastrado
Quando o cliente envia POST /api/auth/setup com username >= 3 chars e password >= 8 chars
Então o usuário é criado em auth_users, uma sessão de 24h é gravada e retorna 201 com Set-Cookie balcao_session

Dado que um usuário erra a senha 5 vezes em menos de 15 minutos
Quando tenta fazer login pela 6ª vez no mesmo IP
Então a API rejeita com HTTP 429 e mensagem de muitas tentativas inválidas
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02, RF-03, RF-04 | Must | Caminho crítico de acesso e proteção de todas as APIs |
| RF-05 | Should | Importante para operação contínua, mas secundário ao login |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/auth.js` | `hashPassword`, `verifyPassword`, `setupInitialUser`, `login`, `getSession`, `logout`, `changePassword` | 🟢 |
| `src/server.js` | Rotas `/api/auth/*` e guarda de sessão | 🟢 |
| `src/db.js` | Tabelas `auth_users` e `auth_sessions` | 🟢 |
