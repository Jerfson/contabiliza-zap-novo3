# Legacy Impact: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/core/db.py` | Persistência (`reminder_rules`) | `delta-de-dados` | MEDIUM | Adiciona coluna `send_time TEXT NOT NULL DEFAULT '00:00'` e migração idempotente `ensure_rule_send_time_column`. |
| `app/schemas/dispatch.py` | Contrato HTTP (`RuleCreate`) | `delta-de-contrato-externo` | LOW | Adiciona campo opcional `send_time: str = "00:00"` na criação de regras. |
| `app/services/rules.py` | Serviço de Regras | `regra-alterada` | MEDIUM | Valida `HH:MM` (`00:00` a `23:59`), persiste `send_time` e ordena `list_rules` por dia e horário. |
| `app/services/dispatcher.py` | Disparador (`process_rules_for_date`) | `regra-alterada` | MEDIUM | Filtra `send_time <= current_time` quando `respectTime=True`, mantendo execução imediata quando falso. |
| `app/main.py` | Agendador (`_scheduler_loop`) | `regra-alterada` | MEDIUM | Reduz ciclo de `3600`s para `60`s e aciona `process_rules_for_date` com `respectTime=True`. |
| `public/index.html` | Apresentação (`#rule-form`) | `regra-alterada` | LOW | Adiciona campo `<input type="time" id="rule-time" value="09:00">` na aba Automações. |
| `public/app.js` | Apresentação (`loadRules`, submit) | `regra-alterada` | LOW | Envia `send_time` na criação de regra e exibe `Dia DD às HH:MM` em `#rules-list`. |
| `tests_py/test_rule_schedule_time.py` | Testes | `componente-novo` | LOW | Cobre validação `HH:MM`, padrão `00:00`, filtro temporal do agendador, idempotência e disparo manual. |

## Diff conceitual por componente

- **Persistência (`app/core/db.py`):** `reminder_rules` passa a armazenar `send_time` (`HH:MM`) com padrão `'00:00'`, preservando retrocompatibilidade para regras antigas.
- **Regras e Agendador (`app/services/rules.py`, `app/services/dispatcher.py`, `app/main.py`):** O agendador checa regras a cada 60 segundos respeitando `send_time`, enquanto o disparo manual sob demanda continua imediato.
- **Apresentação (`public/index.html`, `public/app.js`):** A aba Automações exibe seletor de horário na criação e mostra o horário configurado na listagem.

## Preservadas

- Regra 4 de `_reversa_sdd/domain.md` (faixa de `day_of_month` entre `1` e `28`) continua intacta.
- Regra 5 de `_reversa_sdd/domain.md` e adendo `011-recebimento-por-competencia` (idempotência por `(rule_id, client_id, competence)` e salto de clientes `received`/`in_review`) continuam intactos.

## Modificadas

- `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 4 / Glossário de Regra Automática): regra automática agora inclui horário `send_time` (`HH:MM`), respeitado pelo agendador em ciclos de 60 segundos.
