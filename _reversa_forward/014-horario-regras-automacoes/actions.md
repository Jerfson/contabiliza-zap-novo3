# Actions: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`
> Roadmap: `_reversa_forward/014-horario-regras-automacoes/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 8 |
| Paralelizáveis (`[//]`) | 7 |
| Maior cadeia de dependência | 3 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Adicionar coluna `send_time` em `reminder_rules` e migração idempotente `ensure_rule_send_time_column` em `app/core/db.py` | - | `[//]` | `app/core/db.py` | 🟢 | `[X]` |
| T002 | Adicionar campo `send_time` com padrão `"00:00"` em `RuleCreate` em `app/schemas/dispatch.py` | - | `[//]` | `app/schemas/dispatch.py` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T003 | Validar formato `HH:MM`, persistir `send_time` em `create_rule` e ordenar por `send_time` em `list_rules` em `app/services/rules.py` | T001 | `[//]` | `app/services/rules.py` | 🟢 | `[X]` |
| T004 | Suportar filtro de horário (`respectTime` / `currentTime`) em `process_rules_for_date` em `app/services/dispatcher.py` | T001 | `[//]` | `app/services/dispatcher.py` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T005 | Criar testes automatizados cobrindo criação com `send_time`, rejeição de formato inválido, filtro temporal do agendador e disparo manual | T001, T002, T003, T004 | `[//]` | `tests_py/test_rule_schedule_time.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T006 | Reduzir intervalo de `_scheduler_loop` para `60` segundos e passar `respectTime=True` em `app/main.py` | T004 | `[//]` | `app/main.py` | 🟢 | `[X]` |
| T007 | Adicionar campo `<input type="time" id="rule-time" value="09:00" required />` no formulário `#rule-form` em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T008 | Enviar `send_time` no submit de `#rule-form` e exibir `Dia DD às HH:MM` na tabela `#rules-list` em `public/app.js` | T003, T007 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 8 ações concluídas com sucesso; `pytest -p no:cacheprovider -v` passou 21/21 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-27 | Todas as 8 ações concluídas por `/reversa-coding` | reversa |
