# Adendo: Horário de Envio nas Regras de Automação

- **Identificador da feature:** `014-horario-regras-automacoes`
- **Data:** `2026-11-27`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-27.

## Resumo da entrega

Inclusão do horário de envio (`send_time`, formato `HH:MM` de `00:00` a `23:59`, padrão `00:00`) nas regras recorrentes da aba **Automações**, com verificação automática pelo agendador a cada 60 segundos (`respectTime=True`) e preservação do disparo imediato no botão manual **Processar Lembretes Agora**. Entrega concluída com **8 de 8 ações** finalizadas em `actions.md` e `progress.jsonl` (`21/21` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Modelo de Dados (ERD Embutido)` | `delta-de-dados` | A tabela `reminder_rules` passa a incluir a coluna `send_time TEXT NOT NULL DEFAULT '00:00'` via migração idempotente `ensure_rule_send_time_column`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada HTTP / API` | `delta-de-contrato-externo` | `RuleCreate` (`POST /api/rules`) e `GET /api/rules` passam a aceitar, validar (`HH:MM`) e retornar `send_time`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `regra-alterada` | O agendador `_scheduler_loop` passa a rodar a cada 60s e `process_rules_for_date` filtra `send_time <= hora_atual` quando `respectTime=True`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-alterada` | A aba **Automações** inclui campo `<input type="time" id="rule-time">` no formulário e exibe `Dia DD às HH:MM` em **Regras cadastradas**. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-alterada` | A Regra 4 (Regra Automática) passa a exigir também `send_time` válido (`HH:MM`), respeitado no disparo periódico sem afetar a idempotência da Regra 5. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/014-horario-regras-automacoes/regression-watch.md`.

## Fontes

- `_reversa_forward/014-horario-regras-automacoes/legacy-impact.md`
- `_reversa_forward/014-horario-regras-automacoes/regression-watch.md`
- `_reversa_forward/014-horario-regras-automacoes/requirements.md`
- `_reversa_forward/014-horario-regras-automacoes/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
