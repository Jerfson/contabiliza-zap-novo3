# Disparador — Design Técnico

> Design técnico da unit `disparador` extraído de `src/services/dispatcher.js` e `src/server.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| GET | `/api/dashboard` | Query `days` (15/30/60) | Estatísticas + `certAlerts` + `recentLogs` | 200, 401 |
| GET/POST | `/api/rules` | `{ name, template_id, day_of_month, target_tag?, category? }` | `Rule[]` / `Rule` | 200, 201, 400, 404 |
| PATCH | `/api/rules/:id/toggle` | `{ active? }` | `Rule` | 200, 404 |
| DELETE | `/api/rules/:id` | `id` | `{ deleted: true, id }` | 200, 404 |
| POST | `/api/dispatch/run-rules` | `{ day_of_month?, competence? }` | Resumo de execução | 200, 401 |
| POST | `/api/dispatch/adhoc` | `{ template_id?, custom_body?, category?, tag?, client_ids?, competence?, vencimento? }` | `{ sent, failed, total, logs }` | 200, 400 |
| POST | `/api/dispatch/cert-renewal` | `{ client_ids?, days? }` | `{ sent, failed, total, logs }` | 200, 400 |
| POST | `/api/dispatch/run-cert-alerts` | `{ force? }` | `{ skippedDisabled, sent, skipped, failed, logs }` | 200, 401 |
| GET | `/api/logs` | Query filtros + `limit` (1–500) | `DispatchLog[]` (com `whatsapp_link`) | 200, 401 |

## Fluxo Principal
1. `processRulesForDate` resolve `dayOfMonth` e `competenceKey` (`YYYY-MM`), busca regras ativas do dia e itera sobre clientes ativos da `target_tag`.
2. Checa idempotência em `dispatch_logs`; renderiza mensagem; chama `provider.send` e grava log (`enviado` ou `falhou`).
3. Se `emailProvider` existir, chama `sendSimultaneousEmail` gravando log adicional com `channel = 'email_smtp'`.

## Fluxos Alternativos
- **Alertas automáticos desativados:** `processCertificateAlerts` retorna `{ skippedDisabled: true, ... }` salvo se `force: true`.
- **Nenhum cliente selecionado no avulso/renovação:** Lança `AppError(..., 400)`.

## Dependências
- `clients.js`, `templates.js`, `provider.js`, `settings.js`, `smtp.js` (via `emailProvider`).

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Idempotência baseada em índice SQLite e tabela `cert_alert_dispatches` | `src/db.js:67-68,94-100` | 🟢 |
| Agendador horário em memória (`setInterval` 60 min) | `src/server.js:353-362` | 🟢 |

## Estado Interno
- Persistido em `reminder_rules`, `dispatch_logs` e `cert_alert_dispatches`.

## Observabilidade
- Cada disparo gera registro detalhado em `dispatch_logs` com `status`, `channel`, `error_message` e `sent_at`.

## Riscos e Lacunas
- 🔴 Falhas transitórias de rede não possuem fila de reenvio automático.
