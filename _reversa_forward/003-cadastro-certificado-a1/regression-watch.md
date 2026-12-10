# Regression Watch: 003-cadastro-certificado-a1

> Âncora greenfield (`prd.md` + specs SDD). Os itens abaixo passam a ter peso de regressão após extração `/reversa`.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações

- **W001** (`_reversa_forward/003-cadastro-certificado-a1/requirements.md#4` RN-01): `parseA1Certificate` processa `.pfx`/`.p12` e senha apenas em memória e nunca grava arquivo ou senha em disco/banco.
- **W002** (`_reversa_forward/003-cadastro-certificado-a1/requirements.md#4` RN-02): Migração `ensureClientCertificateColumns` adiciona `document` e `cert_valid_until` sem apagar clientes existentes.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
