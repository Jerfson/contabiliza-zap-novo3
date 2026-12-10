# Roadmap: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`
> Requirements: `_reversa_forward/010-reenvio-retry-falhas/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

A feature adiciona reenvio manual (individual e em lote filtrado) e retentativa automática horária sobre a tabela `dispatch_logs` existente, aproveitando os provedores já abstraídos (`provider` e `smtp`) e os filtros SQL de `list_logs`. Em `app/core/db.py`, uma migração idempotente adiciona a coluna `retry_count` (padrão `0`) em `dispatch_logs`. Em `app/services/dispatcher.py` (ou serviço auxiliar dedicado importado por ele), implementamos o reenvio de um log específico, o reenvio em lote pelos mesmos filtros de `list_logs`, e a varredura automática de logs com `status = 'falhou'` e `retry_count < 3` acoplada ao `_scheduler_loop` em `app/main.py`. Por fim, `app/routers/dispatch.py` expõe os dois endpoints REST e `public/` adiciona os botões na aba Histórico de Envios.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Simplicidade e autocontenção (`_reversa_sdd/prd.md#6-restricoes`) | Usa apenas SQLite + agendador em memória já existentes, sem fila externa | respeita |
| Não-destrutividade e idempotência (`_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas`) | Reenvia apenas `status = 'falhou'` e mantém proteção contra duplicidade de `status = 'enviado'` | respeita |
| Segurança de acesso único (`_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas`) | Novas rotas sob `require_session` no roteador autenticado | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Atualizar o próprio registro em `dispatch_logs` incrementando `retry_count`, atualizando `status`, `error_message` e `sent_at` | Decisão confirmada em `/reversa-clarify`; evita duplicar linhas no histórico e simplifica o limite `retry_count < 3` | Inserir nova linha em `dispatch_logs` a cada tentativa; atualizar sem contador | 🟢 |
| D-02 | Acoplar `process_failed_retries(db, provider, email_provider, max_retries=3)` ao `_scheduler_loop` em `app/main.py` | Reutiliza o ciclo horário existente sem criar novos workers ou dependências | Scheduler separado em thread; configuração dinâmica em `app_settings` | 🟢 |
| D-03 | Reutilizar a construção de `WHERE` dos filtros de `list_logs` (`client_id`, `category`, `competence`, `from`, `to`) no reenvio em lote, fixando `status = 'falhou'` | Garante consistência exata entre o que o usuário vê filtrado na aba Histórico e o que é reenviado em lote | Receber lista explícita de IDs no cliente apenas; duplicar lógica de filtros | 🟢 |
| D-04 | Escolher o canal de reenvio pelo campo `channel` do log (`email_smtp` usa `resolve_active_email_provider`; canais WhatsApp usam `resolve_active_provider`) | Preserva a separação de canais de `dispatch_logs` e respeita fallback para `whatsapp_local` | Sempre disparar ambos os canais no retry | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente: todas as `[DÚVIDA]` foram resolvidas na sessão de `/reversa-clarify` em `2026-11-27`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `db` | `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido` | regra-alterada | Migração idempotente adiciona `retry_count INTEGER NOT NULL DEFAULT 0` em `dispatch_logs` |
| `dispatcher` | `_reversa_sdd/code-analysis.md#8-dispatcher-srcservicesdispatcherjs` | regra-alterada | Adiciona `retry_dispatch_log`, `retry_failed_logs` e `process_failed_retries` |
| `server` | `_reversa_sdd/code-analysis.md#1-server-srcserverjs` | contrato-novo | Expõe `POST /api/logs/{log_id}/retry` e `POST /api/logs/retry-failed` em `app/routers/dispatch.py` e chama `process_failed_retries` no `_scheduler_loop` de `app/main.py` |
| `frontend` | `_reversa_sdd/code-analysis.md#12-frontend-public` | regra-alterada | Exibe coluna/badge de tentativas (`retry_count`), botão **Reenviar** por linha com falha e botão **Reenviar falhas** na barra de ações do histórico |

## 6. Delta no modelo de dados

- Resumo das mudanças: adição da coluna `retry_count INTEGER NOT NULL DEFAULT 0` na tabela `dispatch_logs` e índice auxiliar em `(status, retry_count)` para leitura rápida pelo agendador.
- Detalhe completo em: `_reversa_forward/010-reenvio-retry-falhas/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| API HTTP de Reenvio de Logs | HTTP | `_reversa_forward/010-reenvio-retry-falhas/interfaces/http-logs-retry.md` |

## 8. Plano de migração

1. Executar `ensure_dispatch_retry_columns(conn)` automaticamente dentro de `open_database()` em `app/core/db.py`.
2. Verificar via `PRAGMA table_info(dispatch_logs)` se `retry_count` existe; se ausente, aplicar `ALTER TABLE dispatch_logs ADD COLUMN retry_count INTEGER NOT NULL DEFAULT 0;`.
3. Criar índice `idx_dispatch_retry ON dispatch_logs(status, retry_count)` com `CREATE INDEX IF NOT EXISTS`.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Evolution API local no Docker Desktop continuar offline durante o lote | médio | média | Timeout de 10s por chamada já existente em `EvolutionWhatsappProvider`; falha atualiza `retry_count` e `error_message` sem travar os demais itens do lote |
| Reenvio concorrente (clique manual simultâneo ao ciclo do agendador) | médio | baixa | Revalidar `status = 'falhou'` antes do envio e atualizar o registro de forma atômica |
| Cliente inativado ou com contato removido após a falha original | baixo | baixa | Checar `client.active == 1` e presença de `whatsapp`/`email` antes de chamar o provedor (`RN-03`) |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Suíte `pytest -p no:cacheprovider -v` passando 100% com testes novos cobrindo retry individual, em lote, automático e casos negativos

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-plan` | reversa |
