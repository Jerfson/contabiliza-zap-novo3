# Actions: Conexão QR Code e Webhook 1-Clique da Evolution API

> Identificador: `013-evolution-qrcode-webhook-ui`
> Data: `2026-11-27`
> Roadmap: `_reversa_forward/013-evolution-qrcode-webhook-ui/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 6 |
| Paralelizáveis (`[//]`) | 5 |
| Maior cadeia de dependência | 3 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Adicionar schema `EvolutionWebhookConfigRequest` em `app/schemas/settings.py` | - | `[//]` | `app/schemas/settings.py` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T002 | Implementar `connect_instance`, `logout_instance` e `set_webhook` em `EvolutionWhatsappProvider` em `app/services/provider.py` | - | `[//]` | `app/services/provider.py` | 🟢 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Adicionar testes em `tests_py/test_providers.py` cobrindo `connect_instance`, criação em `404`, `logout_instance`, `set_webhook` e erro sem credenciais | T002 | `[//]` | `tests_py/test_providers.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T004 | Expor `/api/settings/evolution/connect`, `/api/settings/evolution/logout` e `/api/settings/evolution/webhook` em `app/routers/settings.py` | T001, T002 | `[//]` | `app/routers/settings.py` | 🟢 | `[X]` |
| T005 | Adicionar badge de status, painel de QR Code e botões Conectar/Desconectar/Ativar Webhook em `public/index.html` | - | `[//]` | `public/index.html` | 🟢 | `[X]` |
| T006 | Ligar eventos de QR Code, status, desconectar e ativar webhook em `public/app.js` | T004, T005 | - | `public/app.js` | 🟢 | `[X]` |

## Notas de execução

- Todas as 6 ações concluídas com sucesso; `pytest -p no:cacheprovider -v` passou 19/19 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-27 | Todas as 6 ações concluídas por `/reversa-coding` | reversa |
