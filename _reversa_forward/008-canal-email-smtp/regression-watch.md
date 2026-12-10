# Regression Watch: 008-canal-email-smtp

> Âncora greenfield (`prd.md` + specs SDD). Os itens abaixo passam a ter peso de regressão após extração `/reversa`.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações

- **W001** (`_reversa_forward/008-canal-email-smtp/requirements.md#4` RN-01): `getPublicSettings` nunca expõe `smtp_password` em texto claro.
- **W002** (`_reversa_forward/008-canal-email-smtp/requirements.md#4` RN-04, RN-05): Com `smtp_enabled = true`, todo disparo envia também em `email_smtp` e registra `falhou` ("Cliente sem e-mail cadastrado.") quando o cliente não tiver e-mail.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
