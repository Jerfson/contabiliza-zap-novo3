# spec-id: parity-01-auth
# origem: _reversa_sdd/autenticacao/requirements.md, _reversa_sdd/migration/target_architecture.md
# paradigma: hibrido (FastAPI + Pydantic + Depends)

@paridade @critico
Funcionalidade: Autenticação e Guarda de Sessão

  Cenário: Primeiro acesso e proteção de rotas
    Dado que não há usuário cadastrado em auth_users
    Quando GET /api/clients é chamado sem cookie
    Então retorna HTTP 401
    Quando POST /api/auth/setup é chamado com username "admin" e senha de 8+ caracteres
    Então retorna HTTP 201 com cookie balcao_session HttpOnly
    E GET /api/clients passa a retornar HTTP 200

  Cenário: Rate limiting após 5 tentativas inválidas
    Dado um usuário cadastrado
    Quando o cliente envia 5 logins com senha incorreta no mesmo IP
    Então a 6a tentativa retorna HTTP 429
