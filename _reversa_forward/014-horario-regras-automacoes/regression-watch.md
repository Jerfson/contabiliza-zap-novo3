# Regression Watch: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`

## Watch Principal

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` | Regra automática mantém `day_of_month` entre `1` e `28`, possui `send_time` válido (`HH:MM`, padrão `00:00`) e o agendador de 60s só dispara no dia quando `hora_atual >= send_time` | `redação` | Ausência de `send_time` em `reminder_rules` ou retorno do ciclo de 3600s sem filtro temporal |

## Observações

- RF-05 (disparo manual ignora trava de horário) e RN-02 (padrão `00:00` para regras legadas) registrados como referência funcional; cobertos por `tests_py/test_rule_schedule_time.py`.

## Histórico de re-extrações

_(A preencher pelo `/reversa` em futuras re-extrações.)_

## Arquivadas

_(Nenhuma regra arquivada.)_
