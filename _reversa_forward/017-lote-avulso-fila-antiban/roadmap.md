# Roadmap: Envio em Lote no Aviso Avulso com Fila e Proteção Anti-Banimento

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`
> Requirements: `_reversa_forward/017-lote-avulso-fila-antiban/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

A evolução estende o módulo de disparo avulso em `app/services/dispatcher.py`, `app/routers/dispatch.py`, `app/services/settings.py` e `public/app.js` mantendo retrocompatibilidade total com o endpoint síncrono `POST /api/dispatch/adhoc` usado pelos testes existentes. Para a interface web, adicionamos endpoints de ciclo de vida de lote em segundo plano (`POST /api/dispatch/adhoc/start`, `GET /api/dispatch/adhoc/status` e `POST /api/dispatch/adhoc/cancel`) apoiados por um gerenciador de estado em memória no servidor (`AdHocJobManager` vinculado a `app.state`), garantindo execução única por vez (`409` em conflito), cancelamento cooperativo após a mensagem em curso e polling de progresso na aba **Aviso Avulso**. Na camada anti-banimento, `apply_evolution_batch_delay` passa a aceitar parâmetros configuráveis de tamanho de bloco (padrão `20`) e pausa estendida entre blocos (padrão `120`–`180`s), persistidos em `app_settings` e editáveis na aba **Configurações**.

## 2. Princípios aplicados

> Nenhum arquivo `.reversa/principles.md` configurado no projeto; diretrizes herdadas do `AGENTS.md` (não quebrar contratos legados nem testes existentes).

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| Retrocompatibilidade da API legada | Mantém `POST /api/dispatch/adhoc` síncrono funcionando para chamadores/testes existentes e adiciona rotas dedicadas `/start`, `/status`, `/cancel` | respeita |
| Segurança de segredos em `app_settings` | Novos campos de configuração são numéricos e não envolvem segredos nem alteram cifragem DPAPI | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Expor `/api/dispatch/adhoc/start`, `/status` e `/cancel` em vez de quebrar `POST /api/dispatch/adhoc` | Preserva 100% dos testes existentes (`test_core.py`, `test_receipts.py`, `test_retry.py`) que esperam `{sent, failed, total, logs}` síncrono | Alterar `POST /api/dispatch/adhoc` para retornar `202` quebraria testes e clientes antigos | 🟢 |
| D-02 | Gerenciar o job ativo em memória via `asyncio.Task` + `asyncio.Event` de cancelamento em `app.state` | Arquitetura do sistema é monolito de processo único (`_reversa_sdd/architecture.md#Visão Geral Arquitetural`); cada mensagem já é persistida em `dispatch_logs` imediatamente | Fila em tabela SQLite + worker separado adicionaria complexidade sem ganho em processo único | 🟢 |
| D-03 | Aplicar pausa estendida entre blocos apenas quando `provider.channel == "evolution_api"` e `_client_factory is None` | Mantém `LocalWhatsappProvider` imediato e testes unitários rápidos, seguindo o mesmo padrão de `apply_evolution_batch_delay` (`015-delay-lote-evolution-api.md`) | Pausar também em `LocalWhatsappProvider` ou em testes com mock deixaria o fluxo artificialmente lento | 🟢 |
| D-04 | Persistir `adhoc_batch_size`, `adhoc_block_pause_min_seconds` e `adhoc_block_pause_max_seconds` como chaves em `app_settings` | Reaproveita o modelo chave-valor existente sem migração de tabela | Criar nova tabela dedicada de configuração de disparo | 🟢 |
| D-05 | No frontend (`public/app.js`), confirmar via `window.confirm` antes de enviar quando `selectedIds.length === 0 && !tag` | Cumpre `RF-07` com UX direta e zero risco de disparo acidental para 60+ clientes | Bloquear envio global ou criar modal customizado pesado | 🟡 |

## 4. Premissas

> Nenhuma premissa pendente — todas as `[DÚVIDA]` foram resolvidas em `/reversa-clarify` (sessão `2026-12-10`).

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|---|---|---|---|
| Disparador (`app/services/dispatcher.py`) | `_reversa_sdd/disparador/design.md` | contrato-novo / regra-alterada | Adiciona pausa entre blocos configurável e gerenciador de lote assíncrono com trava de concorrência e cancelamento |
| Rotas de Disparo (`app/routers/dispatch.py`) | `_reversa_sdd/disparador/design.md#Interface` | contrato-novo | Adiciona `POST /api/dispatch/adhoc/start`, `GET /api/dispatch/adhoc/status` e `POST /api/dispatch/adhoc/cancel` |
| Configurações (`app/services/settings.py`, `app/schemas/settings.py`) | `_reversa_sdd/configuracoes/design.md` | contrato-alterado | Expõe e valida `adhoc_batch_size`, `adhoc_block_pause_min_seconds` e `adhoc_block_pause_max_seconds` |
| Frontend SPA (`public/index.html`, `public/app.js`) | `_reversa_sdd/architecture.md#Visão Geral Arquitetural` | regra-alterada | Trava botão durante lote, faz polling de progresso, exibe botão Cancelar, confirma envio global e corrige toast de erro/parcial |

## 6. Delta no modelo de dados

- Resumo das mudanças: Nenhuma alteração de DDL/tabelas; inclusão de 3 chaves opcionais na tabela chave-valor `app_settings` (`adhoc_batch_size`, `adhoc_block_pause_min_seconds`, `adhoc_block_pause_max_seconds`).
- Detalhe completo em: `_reversa_forward/017-lote-avulso-fila-antiban/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| Endpoints de Lote Avulso (`/api/dispatch/adhoc/start`, `/status`, `/cancel`) e Settings | HTTP | `_reversa_forward/017-lote-avulso-fila-antiban/interfaces/adhoc-batch-api.md` |

## 8. Plano de migração

`n/a` — chaves novas em `app_settings` possuem fallback automático para os valores padrão (`20`, `120`, `180`) em `get_raw_settings` quando ausentes no banco.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Usuário fechar o app/servidor durante lote em andamento | médio | baixo | Cada envio já grava imediatamente em `dispatch_logs`; o estado em memória é limpo no shutdown e não corrompe o banco |
| Concorrência no SQLite entre task em background e requisições HTTP | médio | baixo | `sqlite3.connect(..., check_same_thread=False)` já é o padrão do app em processo único; operações no DB são curtas e síncronas entre `await` |
| Intervalo mínimo maior que máximo nas Configurações | baixo | médio | Validação explícita em `settings.py` rejeita `min > max` ou valores negativos com `400` |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Re-extração reversa executada e sem regressão vermelha (recomendado, não obrigatório)

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-12-10 | Versão inicial gerada por `/reversa-plan` | reversa |
