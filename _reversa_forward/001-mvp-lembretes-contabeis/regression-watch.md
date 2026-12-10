# Regression Watch: 001-mvp-lembretes-contabeis

> Feature greenfield, sem regras 🟢 pré-existentes. Os RFs abaixo ganham peso de regressão quando `/reversa` for executado sobre o código novo.

## Watch principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| - | - | *(vazio no cenário greenfield)* | - | - |

## Observações (RFs 🟡 implementados das specs SDD)

- **W001** (`_reversa_sdd/sdd/client-management.md#6.1` RF-01/RF-04): Cadastro de clientes normaliza WhatsApp para DDI 55 e bloqueia duplicidades com HTTP 409.
- **W002** (`_reversa_sdd/sdd/template-engine.md#6.1` RF-02/RF-04): Seed inicial cria 3 templates padrão e `renderTemplate` interpola `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}` sem `eval`.
- **W003** (`_reversa_sdd/sdd/reminder-dispatcher.md#6.1` RF-02/RF-03): `processRulesForDate` garante idempotência por `(rule_id, client_id, competence)` e ignora clientes inativos.

## Histórico de re-extrações

*(vazio)*

## Arquivadas

*(vazio)*
