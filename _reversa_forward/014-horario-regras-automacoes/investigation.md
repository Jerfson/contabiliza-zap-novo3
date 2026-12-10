# Investigation: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`

## 1. Estado atual observado no código

- `app/core/db.py`: tabela `reminder_rules` possui `day_of_month INTEGER NOT NULL CHECK(day_of_month BETWEEN 1 AND 28)` e nenhuma coluna de hora/minuto. Migrações idempotentes seguem o padrão `PRAGMA table_info(...)` + `ALTER TABLE ... ADD COLUMN ...`.
- `app/schemas/dispatch.py`: `RuleCreate` aceita `name`, `template_id`, `day_of_month`, `target_tag`, `category`.
- `app/services/rules.py`: `list_rules` ordena por `r.day_of_month ASC, r.id ASC`; `create_rule` valida `day_of_month` entre `1` e `28`.
- `app/services/dispatcher.py`: `process_rules_for_date` consulta `WHERE r.active = 1 AND r.day_of_month = ?`, sem filtro de hora.
- `app/main.py`: `_scheduler_loop` executa `await asyncio.sleep(3600)` antes de chamar `process_rules_for_date(db, wa, {}, mail)`. Em `__main__`, `create_app(enable_scheduler=True)` liga o agendador automaticamente.
- `public/index.html` e `public/app.js`: formulário `#rule-form` envia `name`, `template_id`, `day_of_month`, `target_tag` para `POST /api/rules`; tabela `#rules-list` exibe `Dia ${r.day_of_month}`.

## 2. Alternativas avaliadas

1. **String `HH:MM` (24h) vs. inteiro `hour`/`minute`:** String `HH:MM` alinhada com `<input type="time">` do HTML5 (que sempre retorna e aceita `HH:MM` em 24h) e permite comparação lexicográfica segura (`'09:00' <= '18:08'`).
2. **Loop de 60s vs. `APScheduler`:** O projeto preza por simplicidade e zero dependências extras de fila/scheduler; reduzir `asyncio.sleep(3600)` para `asyncio.sleep(60)` resolve com 1 linha e mantém compatibilidade com o restante do app.
3. **`respect_time` no `process_rules_for_date`:** Passando `options={"respectTime": True, "currentTime": "HH:MM"}` (ou `respect_time=True` com fallback `datetime.now().strftime("%H:%M")`), fica trivial testar unitariamente horários diferentes sem depender do relógio real do sistema operacional.
