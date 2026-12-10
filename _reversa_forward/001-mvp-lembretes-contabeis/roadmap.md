# Roadmap: MVP Lembretes Automáticos e Mensagens Personalizadas

> Identificador: `001-mvp-lembretes-contabeis`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/001-mvp-lembretes-contabeis/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Aplicação web full-stack autocontida em **Node.js 24+** usando exclusivamente módulos nativos (`node:http`, `node:sqlite`, `node:fs`, `node:path`, `node:test`), sem dependências externas obrigatórias. O backend expõe uma API REST JSON em `/api/*` e serve uma SPA web responsiva e limpa em `public/` (HTML/CSS/JS vanilla modular) com abas para Dashboard, Clientes, Templates, Automações, Aviso Avulso e Histórico.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| I. Simplicidade operacional (PRD) | Zero dependências externas obrigatórias; roda com `node src/server.js` | respeita |
| II. Idempotência e segurança de dados | Prepared statements SQLite e chave `(rule_id, client_id, competence)` | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Node.js 24+ com `node:http` e `node:sqlite` (`DatabaseSync`) | Zero instalação de pacotes, inicialização instantânea, ACID local em arquivo único | Express + better-sqlite3, Next.js + Prisma | 🟡 |
| D-02 | Frontend SPA em HTML/CSS/JS vanilla servido pelo próprio servidor Node | Sem etapa de build, carregamento rápido, fácil manutenção | React + Vite | 🟡 |
| D-03 | Interface `MessageProvider` com `LocalWhatsappProvider` padrão + link `wa.me` | Funciona imediatamente sem API paga e permite plugar Evolution/Meta API depois | Exigir token WhatsApp Cloud no MVP | 🟡 |
| D-04 | Agendador em memória (`setInterval` horário) + endpoint manual `/api/dispatch/run-rules` | Permite automação contínua enquanto rodando e simulação/execução imediata sob demanda | Cron externo do SO | 🟡 |

## 4. Premissas

| Premissa | Origem (`requirements.md` seção) | Risco se errada |
|---|---|---|
| Sem autenticação obrigatória no MVP (uso em máquina/rede local do escritório) | Seção 10 (`[DÚVIDA]` 1) | Médio — se exposto na internet, precisará de middleware de auth |
| Provedor local com log + link `wa.me` atende o MVP antes de escolher API externa | Seção 10 (`[DÚVIDA]` 2) | Baixo — interface `MessageProvider` já isola a troca futura |

## 5. Delta arquitetural

| Componente | Arquivo de origem | Tipo de mudança | Resumo |
|---|---|---|---|
| `client-management` | `_reversa_sdd/sdd/client-management.md` | componente-novo | Repositório SQLite, normalização de WhatsApp e rotas `/api/clients` |
| `template-engine` | `_reversa_sdd/sdd/template-engine.md` | componente-novo | Seed inicial, interpolador `{{var}}` e rotas `/api/templates` |
| `reminder-dispatcher` | `_reversa_sdd/sdd/reminder-dispatcher.md` | componente-novo | Regras mensais, processador idempotente, provedor abstraído e `/api/rules`, `/api/dispatch`, `/api/logs`, `/api/dashboard` |

## 6. Delta no modelo de dados

- Resumo das mudanças: Criação inicial de 4 tabelas no SQLite (`clients`, `templates`, `reminder_rules`, `dispatch_logs`) com índices para busca e idempotência.
- Detalhe completo em: `_reversa_forward/001-mvp-lembretes-contabeis/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| API REST `/api/*` (uso interno SPA) | HTTP JSON | Especificado nos componentes SDD e `actions.md` |

## 8. Plano de migração

1. Na inicialização do servidor (`src/db.js`), executar `CREATE TABLE IF NOT EXISTS` para todas as tabelas e rodar seed idempotente dos 3 templates padrão caso `templates` esteja vazia.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Envio duplicado ao clicar 2x em processar | Médio | Média | Checagem transacional em `dispatch_logs` por `(rule_id, client_id, competence)` |
| Telefone digitado com formatação variada | Baixo | Alta | Função `normalizeWhatsapp()` com validação de 10-13 dígitos e prefixo `55` |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes automatizados (`node --test`) passando
- [ ] `legacy-impact.md` e `regression-watch.md` gerados

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` (modo expresso) | reversa |
