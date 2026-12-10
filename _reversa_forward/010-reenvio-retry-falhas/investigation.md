# Investigation: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`

## 1. Estado atual observado no código Python

- **Banco de dados (`app/core/db.py`):** a tabela `dispatch_logs` possui `id`, `rule_id`, `client_id`, `template_id`, `category`, `competence`, `rendered_message`, `channel`, `status` (`agendado`, `enviado`, `falhou`), `error_message` e `sent_at`. Já existe o padrão `ensure_client_certificate_columns(conn)` para migrações idempotentes em bases existentes (`data/balcao.sqlite`).
- **Disparador (`app/services/dispatcher.py`):** `list_logs(db, filters)` monta `WHERE` parametrizado com `client_id`, `category`, `status`, `competence`, `from` e `to`. O campo `channel` diferencia `whatsapp_local`, `evolution_api` e `email_smtp`.
- **Agendador (`app/main.py`):** `_scheduler_loop(db)` roda a cada `3600` segundos quando `enable_scheduler=True` e chama `process_rules_for_date` e `process_certificate_alerts`.
- **Rotas (`app/routers/dispatch.py`):** todas as rotas `/api/rules`, `/api/dispatch/*` e `/api/logs` estão protegidas por `Depends(require_session)`.

## 2. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| Atualizar `dispatch_logs` in-place + `retry_count` | Histórico conciso; fácil filtrar `retry_count < 3` no agendador | Perde timestamp individual das tentativas intermediárias | **Adotada** (confirmada em `/reversa-clarify`) |
| Criar nova linha em `dispatch_logs` por tentativa | Histórico completo de tentativas | Polui listagem e exige agrupamento para saber quantas vezes já tentou | Descartada |
| Fila separada em tabela `retry_queue` | Desacoplamento total | Complexidade desnecessária para processo único SQLite | Descartada |

## 3. Padrões aplicáveis

- **Migração idempotente em SQLite:** seguir exatamente `ensure_client_certificate_columns` em `app/core/db.py`.
- **Provedores injetáveis para testes:** funções de retry devem aceitar `provider` e `email_provider` opcionais (fazendo fallback para `resolve_active_provider(db)` e `resolve_active_email_provider(db)`), permitindo testes unitários e de integração sem rede real, seguindo o padrão de `tests_py/test_providers.py` e `tests_py/test_core.py`.
