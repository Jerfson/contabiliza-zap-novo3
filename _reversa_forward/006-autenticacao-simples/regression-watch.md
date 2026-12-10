# Regression Watch: 006-autenticacao-simples

> Âncora greenfield (`prd.md` + specs SDD). Os itens abaixo passam a ter peso de regressão após extração `/reversa`.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações

- **W001** (`_reversa_forward/006-autenticacao-simples/requirements.md#4` RN-01): Rotas `/api/*` protegidas retornam HTTP 401 sem cookie `balcao_session` válido.
- **W002** (`_reversa_forward/006-autenticacao-simples/requirements.md#4` RN-02): Senhas são gravadas exclusivamente com `scryptSync` + salt aleatório e comparadas via `timingSafeEqual`.
- **W003** (`_reversa_forward/006-autenticacao-simples/requirements.md#4` RN-05): Setup inicial só é permitido quando `auth_users` está vazia; chamadas subsequentes retornam HTTP 409.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
