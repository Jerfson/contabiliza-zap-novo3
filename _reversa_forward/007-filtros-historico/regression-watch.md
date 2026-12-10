# Regression Watch: 007-filtros-historico

> Âncora greenfield (`prd.md` + specs SDD). Os itens abaixo passam a ter peso de regressão após extração `/reversa`.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações

- **W001** (`_reversa_forward/007-filtros-historico/requirements.md#4` RN-01): `listLogs` aplica filtros em SQL antes do `LIMIT`, garantindo retorno de registros antigos em bases com mais de 100 envios.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
