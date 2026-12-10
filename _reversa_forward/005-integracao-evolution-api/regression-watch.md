# Regression Watch: 005-integracao-evolution-api

> Âncora greenfield (`prd.md` + specs SDD). Os itens abaixo passam a ter peso de regressão após extração `/reversa`.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações

- **W001** (`_reversa_forward/005-integracao-evolution-api/requirements.md#4` RN-01): `getPublicSettings` nunca expõe `evolution_api_key` em texto claro.
- **W002** (`_reversa_forward/005-integracao-evolution-api/requirements.md#4` RN-02): Falha na Evolution API grava `status = 'falhou'` mantendo `whatsapp_link` para reenvio manual.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
