# Regression Watch: 009-auto-alertas-certificado-a1

> Âncora greenfield (`prd.md` + specs SDD). Os itens abaixo passam a ter peso de regressão após extração `/reversa`.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações

- **W001** (`_reversa_forward/009-auto-alertas-certificado-a1/requirements.md#4` RN-02, RN-03): `processCertificateAlerts` garante idempotência por `(client_id, cert_valid_until, milestone)` e libera novo ciclo quando `cert_valid_until` é atualizada.
- **W002** (`_reversa_forward/009-auto-alertas-certificado-a1/requirements.md#4` RN-05): Certificados vencidos (`daysRemaining < 0`) disparam no máximo 1 vez no marco `expired`.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
