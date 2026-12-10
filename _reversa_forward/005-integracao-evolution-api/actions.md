# Actions: Aba de Configurações e Envio Real via Evolution API

> Identificador: `005-integracao-evolution-api`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/005-integracao-evolution-api/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 7 |
| Paralelizáveis (`[//]`) | 2 |
| Maior cadeia de dependência | 5 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Criar tabela `app_settings` no schema de `src/db.js` | - | `[//]` | `src/db.js` | 🟡 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T002 | Criar `src/services/settings.js` com leitura mascarada, salvamento e preservação de `evolution_api_key` | T001 | - | `src/services/settings.js` | 🟡 | `[X]` |
| T003 | Adicionar `EvolutionWhatsappProvider` (envio + teste de conexão com timeout 10s) e `resolveActiveProvider` em `src/services/provider.js` | T002 | `[//]` | `src/services/provider.js` | 🟡 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Criar `tests/evolution.test.js` cobrindo mascaramento de API Key, fallback local, envio mockado, timeout/erro e teste de conexão | T003 | `[//]` | `tests/evolution.test.js` | 🟡 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T005 | Adicionar rotas `/api/settings`, `/api/settings/test-evolution` e resolução dinâmica de provedor nos disparos em `src/server.js` | T003 | - | `src/server.js` | 🟡 | `[X]` |
| T006 | Adicionar item de menu e painel da aba **Configurações** em `public/index.html` | T005 | - | `public/index.html` | 🟡 | `[X]` |
| T007 | Implementar carregamento/salvamento de configurações e botão **Testar Conexão** em `public/app.js` | T006 | - | `public/app.js` | 🟡 | `[X]` |

## Notas de execução

- Todas as 7 ações concluídas com sucesso; `npm test` passou 16/16 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 7 ações concluídas por `/reversa-coding` | reversa |
