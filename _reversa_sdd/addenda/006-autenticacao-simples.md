# Adendo: Autenticação Simples (Login e Senha)

- **Identificador da feature:** `006-autenticacao-simples`
- **Data:** `2026-11-23`
- **Cenário:** `greenfield`

## Vigência

Vigente desde 2026-11-23.

## Resumo da entrega

Proteção de acesso ao sistema e às APIs administrativas por meio de conta única do escritório com setup inicial obrigatório no primeiro acesso, login com rate limit, sessão persistida em SQLite via cookie `HttpOnly` (24h), logout e troca de senha em Configurações. Entrega concluída com **7 de 7 ações** finalizadas em `actions.md` e `progress.jsonl`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/prd.md` | `6. Restrições` | `componente-novo` | Passa a exigir autenticação por usuário e senha únicos (com setup inicial obrigatório no primeiro acesso e hash `scryptSync`) antes de liberar dados e credenciais. |
| `_reversa_sdd/sdd/reminder-dispatcher.md` | `6.1 Requisitos Principais` | `componente-novo` | Todas as rotas `/api/*` (exceto `/api/auth/status`, `/api/auth/setup`, `/api/auth/login` e `/api/auth/logout`) passam a exigir cookie de sessão válido (`401` quando ausente/expirado); o agendador interno continua executando sem sessão web. |
| `_reversa_sdd/sdd/client-management.md` | `6.2 Fluxo Principal` | `componente-novo` | A interface passa a exibir tela de Setup Inicial / Login antes do painel principal, botão "Sair" na sidebar e formulário de troca de senha em Configurações. |

## Regras sob vigilância

- `W001`, `W002`, `W003` — ver `_reversa_forward/006-autenticacao-simples/regression-watch.md`.

## Fontes

- `_reversa_forward/006-autenticacao-simples/legacy-impact.md`
- `_reversa_forward/006-autenticacao-simples/regression-watch.md`
- `_reversa_forward/006-autenticacao-simples/requirements.md`
- `_reversa_forward/006-autenticacao-simples/progress.jsonl`
- `_reversa_sdd/prd.md`
- `_reversa_sdd/sdd/reminder-dispatcher.md`
- `_reversa_sdd/sdd/client-management.md`
