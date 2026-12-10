# Roadmap: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`
> Requirements: `_reversa_forward/014-horario-regras-automacoes/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Adicionaremos a coluna `send_time TEXT NOT NULL DEFAULT '00:00'` na tabela `reminder_rules` via migração idempotente em `app/core/db.py` (seguindo o padrão já usado em `ensure_receipt_status_column`). O schema `RuleCreate` e o serviço `app/services/rules.py` passarão a validar e persistir `send_time` no formato `HH:MM` (`00:00` a `23:59`, padrão `00:00` quando omitido). Em `app/services/dispatcher.py`, `process_rules_for_date` receberá `respect_time: bool = False` (ou opção equivalente): o agendador automático em `app/main.py` — cujo intervalo cairá de `3600`s para `60`s — chamará com `respect_time=True` comparando `HH:MM` atual `>= send_time`, enquanto `POST /api/dispatch/run-rules` manterá execução imediata independente do horário. Na UI (`public/index.html` e `public/app.js`), adicionaremos `<input type="time">` na aba **Automações** e exibiremos o horário na tabela de regras.

## 2. Princípios aplicados

N/A — não há `.reversa/principles.md` ativo no projeto; mantidas as restrições de autocontenção, idempotência e compatibilidade com o banco SQLite existente.

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Armazenar horário como `send_time TEXT NOT NULL DEFAULT '00:00'` no formato `HH:MM` (24h) | Comparação lexicográfica direta (`'18:08' >= '09:00'`), leitura simples na UI e migração idempotente sem quebrar regras antigas | Duas colunas `hour` + `minute` (mais verboso); minutos desde meia-noite (exige conversão na API/UI) | 🟢 |
| D-02 | Padrão `'00:00'` no banco/API para omissão e `'09:00'` como valor inicial no `<input type="time">` da UI | Regras legadas continuam elegíveis desde o início do dia; novas regras pela UI já vêm com horário comercial sugerido | Padrão `'09:00'` no banco (poderia atrasar regras legadas que antes rodavam às 08:00) | 🟡 |
| D-03 | Reduzir `_scheduler_loop` em `app/main.py` de `3600`s para `60`s | Necessário para precisão de ~1 minuto no horário configurado e para viabilizar testes rápidos | Manter 3600s (atraso de até 1h); usar APScheduler/Celery (dependência externa desnecessária) | 🟢 |
| D-04 | `process_rules_for_date` aceita flag `respect_time` (ativada no `_scheduler_loop`, desativada no botão manual `POST /api/dispatch/run-rules`) | Preserva o botão "Processar Lembretes Agora" como disparo imediato para testes e operação sob demanda | Bloquear o botão manual fora do horário (pior UX para operador) | 🟡 |

## 4. Premissas

Nenhuma `[DÚVIDA]` aberta em `requirements.md`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| Persistência (`app/core/db.py`) | `_reversa_sdd/architecture.md#Modelo de Dados (ERD Embutido)` | regra-alterada | Migração idempotente `ensure_rule_send_time_column` adiciona `send_time` em `reminder_rules`. |
| Regras (`app/schemas/dispatch.py`, `app/services/rules.py`) | `_reversa_sdd/architecture.md#Camada de Serviços` | contrato-alterado | Validação estrita `HH:MM` e persistência/listagem de `send_time`. |
| Agendador e Disparador (`app/main.py`, `app/services/dispatcher.py`) | `_reversa_sdd/addenda/010-reenvio-retry-falhas.md#Impacto por artefato da extração` | regra-alterada | `_scheduler_loop` roda a cada 60s e `process_rules_for_date` filtra `r.send_time <= now_hhmm` quando `respect_time=True`. |
| Apresentação (`public/index.html`, `public/app.js`) | `_reversa_sdd/architecture.md#Camada de Apresentação` | regra-alterada | Campo `<input type="time" id="rule-time">` no formulário e exibição do horário na lista de regras. |

## 6. Delta no modelo de dados

- Resumo das mudanças: Adição da coluna `send_time TEXT NOT NULL DEFAULT '00:00'` na tabela `reminder_rules`, com migração idempotente no startup (`ensure_rule_send_time_column`).
- Detalhe completo em: `_reversa_forward/014-horario-regras-automacoes/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| API de Regras (`/api/rules`) | HTTP | `_reversa_forward/014-horario-regras-automacoes/interfaces/rules-api.md` |

## 8. Plano de migração

1. Adicionar `send_time TEXT NOT NULL DEFAULT '00:00'` no `CREATE TABLE IF NOT EXISTS reminder_rules` em `app/core/db.py`.
2. Criar e chamar `ensure_rule_send_time_column(conn)` em `open_database()` para bancos SQLite já existentes (`data/balcao.sqlite`).
3. Nenhuma intervenção manual necessária; registros antigos passam a ter `send_time = '00:00'` automaticamente.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Certificados A1 e retries horários passarem a ser consultados a cada 60s | baixo | alta | `process_certificate_alerts` e `process_failed_retries` já são idempotentes (`cert_alert_dispatches` e `retry_count < 3`) e usam queries leves em SQLite local |
| Diferença entre fuso do navegador e fuso do servidor Windows local | médio | baixa | Servidor e navegador rodam localmente no mesmo fuso (`America/Sao_Paulo`); documentar uso da hora local do servidor (`datetime.now()`) |
| Cliente já recebido/enviado não disparar em reteste no mesmo mês | baixo | média | Comportamento esperado de idempotência; documentado em `onboarding.md` |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes `pytest -p no:cacheprovider -v` passando 100% (incluindo novos testes de horário válido/inválido e filtro temporal no agendador)
- [ ] `regression-watch.md` gerado
- [ ] Delivery sincronizada com `/reversa-sync` em `_reversa_sdd/addenda/`

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-plan` | reversa |
