# Roadmap: Aba de Configurações e Envio Real via Evolution API

> Identificador: `005-integracao-evolution-api`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/005-integracao-evolution-api/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Criar uma tabela `app_settings` (`key`, `value`, `updated_at`) em `src/db.js` e um serviço `src/services/settings.js` para ler/salvar as configurações (`provider_mode`, `evolution_url`, `evolution_instance`, `evolution_api_key`) com mascaramento da API Key no `GET`. Em `src/services/provider.js`, adicionar `EvolutionWhatsappProvider` (usando `fetch` nativo do Node 24 com `AbortSignal.timeout(10000)` para `POST /message/sendText/{instance}` e `GET /instance/connectionState/{instance}`) e um `resolveActiveProvider(db)` que escolhe `EvolutionWhatsappProvider` quando configurado ou faz fallback automático para `LocalWhatsappProvider`. Na UI, adicionar a aba **Configurações** com formulário e botão **Testar Conexão**.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| I. Zero dependências extras | Usa `fetch` e `AbortSignal.timeout` nativos do Node 24 | respeita |
| II. Proteção de credenciais | `evolution_api_key` não é retornada em claro no `GET /api/settings` | respeita |
| III. Transparência de falhas | Erros/timeouts na Evolution API gravam `status = 'falhou'` com `error_message` e link `wa.me` preservado | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Tabela chave/valor `app_settings` no SQLite | Flexível para futuras configurações (SMTP, horário do agendador) sem novas migrações | Colunas fixas em tabela única | 🟡 |
| D-02 | Resolver provedor dinamicamente via `resolveActiveProvider(db)` em cada disparo | Alterar configurações na aba já reflete imediatamente sem reiniciar o servidor | Instanciar provedor só no boot | 🟡 |
| D-03 | `EvolutionWhatsappProvider` aceita `fetchImpl` injetável | Permite testar 100% offline com mocks em `node --test` | Testes dependentes de servidor externo | 🟡 |

## 4. Premissas

- Nenhuma `[DÚVIDA]` pendente.

## 5. Delta arquitetural

| Componente | Arquivo de origem | Tipo de mudança | Resumo |
|---|---|---|---|
| `reminder-dispatcher` | `_reversa_sdd/sdd/reminder-dispatcher.md` | regra-alterada | Novo `src/services/settings.js`, `EvolutionWhatsappProvider` em `provider.js`, resolução dinâmica em `server.js` e aba Configurações em `public/` |

## 6. Delta no modelo de dados

- Resumo das mudanças: Criação da tabela `app_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT NOT NULL)`.
- Detalhe completo em: `_reversa_forward/005-integracao-evolution-api/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| `GET/PUT /api/settings`, `POST /api/settings/test-evolution` e Evolution API v2 | HTTP JSON | `_reversa_forward/005-integracao-evolution-api/interfaces/evolution-settings.md` |

## 8. Plano de migração

1. `CREATE TABLE IF NOT EXISTS app_settings (...)` em `src/db.js`.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Evolution API lentidão/indisponibilidade travar lote | Médio | Média | `AbortSignal.timeout(10000)` por envio e isolamento por cliente |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes automatizados (com mock de `fetch`) cobrindo envio, erro/timeout, teste de conexão e mascaramento de API Key

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
