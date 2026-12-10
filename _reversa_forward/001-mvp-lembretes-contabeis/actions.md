# Actions: MVP Lembretes Automáticos e Mensagens Personalizadas

> Identificador: `001-mvp-lembretes-contabeis`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/001-mvp-lembretes-contabeis/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 12 |
| Paralelizáveis (`[//]`) | 4 |
| Maior cadeia de dependência | 5 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Criar `package.json` com type module e scripts `start` e `test` | - | `[//]` | `package.json` | 🟡 | `[X]` |
| T002 | Criar camada de banco SQLite (`src/db.js`) com schema e seed inicial de 3 templates | T001 | - | `src/db.js` | 🟡 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Implementar serviço de clientes (`src/services/clients.js`) com normalização de WhatsApp e filtros | T002 | `[//]` | `src/services/clients.js` | 🟡 | `[X]` |
| T004 | Implementar motor de templates (`src/services/templates.js`) com interpolação segura de variáveis | T002 | `[//]` | `src/services/templates.js` | 🟡 | `[X]` |
| T005 | Implementar abstração de provedor (`src/services/provider.js`) com `LocalWhatsappProvider` e gerador `wa.me` | T001 | `[//]` | `src/services/provider.js` | 🟡 | `[X]` |
| T006 | Implementar agendador e disparador (`src/services/dispatcher.js`) com idempotência por competência | T003, T004, T005 | - | `src/services/dispatcher.js` | 🟡 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T007 | Criar suíte de testes unitários e de integração (`tests/core.test.js`) cobrindo clientes, templates e idempotência | T006 | - | `tests/core.test.js` | 🟡 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T008 | Criar servidor HTTP e API REST (`src/server.js`) com endpoints `/api/clients`, `/api/templates`, `/api/rules`, `/api/dispatch`, `/api/logs`, `/api/dashboard` | T006 | - | `src/server.js` | 🟡 | `[X]` |
| T009 | Criar estrutura HTML principal (`public/index.html`) com navegação por abas e modais | T008 | - | `public/index.html` | 🟡 | `[X]` |
| T010 | Criar folha de estilos (`public/styles.css`) com layout limpo, responsivo e badges de status | T009 | `[//]` | `public/styles.css` | 🟡 | `[X]` |
| T011 | Criar lógica frontend (`public/app.js`) integrando Dashboard, Clientes, Templates com preview, Automações, Aviso Avulso e Histórico | T009 | - | `public/app.js` | 🟡 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T012 | Criar `README.md` com instruções de uso, estrutura do projeto e execução dos testes | T011 | - | `README.md` | 🟡 | `[X]` |

## Notas de execução

- Todas as 12 ações executadas com sucesso após liberação de `.reversa/reversa-config.json`.
- `npm test` executado com 5/5 testes passando.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` (modo expresso) | reversa |
| 2026-11-23 | Todas as 12 ações concluídas por `/reversa-coding` | reversa |
