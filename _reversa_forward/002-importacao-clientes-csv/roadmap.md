# Roadmap: Importação de Clientes em Lote via CSV

> Identificador: `002-importacao-clientes-csv`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/002-importacao-clientes-csv/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Adicionar um parser CSV nativo em JavaScript puro (`src/services/csv-import.js`, sem dependências externas) com detecção automática de separador (`,` ou `;`), suporte a aspas, normalização de cabeçalhos e reuso direto de `normalizeWhatsapp` e `parseTags` de `src/services/clients.js`. A API ganha endpoints de pré-visualização (`POST /api/clients/import/preview`), confirmação transacional em lote (`POST /api/clients/import/commit`) e download de modelo (`GET /api/clients/import/template`), conectados a um modal de importação na aba **Clientes** (`public/index.html`, `public/app.js`).

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| I. Zero dependências externas | Parser CSV escrito em JS puro (suporta RFC 4180 básico + `;` PT-BR) | respeita |
| II. Integridade de dados | Reaproveita `normalizeWhatsapp` e insere lote em transação SQLite (`BEGIN`/`COMMIT`), ignorando duplicados | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Enviar conteúdo CSV como texto JSON (`{ csvText }`) no MVP | Dispensa parser `multipart/form-data` manual em `node:http` mantendo limite de 2 MB | Multipart stream parser ou biblioteca `multer` | 🟡 |
| D-02 | Parser CSV próprio com detecção automática de `,` vs `;` na linha de cabeçalho | Planilhas Excel em PT-BR exportam com `;` por padrão | Exigir apenas `,` | 🟡 |
| D-03 | Transação SQLite explícita no commit do lote | Garante performance (< 50ms para 1.000 linhas) e atomicidade | Inserts individuais fora de transação | 🟡 |

## 4. Premissas

| Premissa | Origem (`requirements.md` seção) | Risco se errada |
|---|---|---|
| Aceitar sinônimos comuns de cabeçalho (`cliente`→`nome`, `razao_social`→`empresa`, `telefone`/`celular`→`whatsapp`, `e-mail`→`email`) | Seção 10 (`[DÚVIDA]` restante) | Baixo — reduz erro do usuário ao importar planilhas prontas |

## 5. Delta arquitetural

| Componente | Arquivo de origem | Tipo de mudança | Resumo |
|---|---|---|---|
| `client-management` | `_reversa_sdd/sdd/client-management.md` | regra-alterada | Novo módulo `src/services/csv-import.js`, 3 rotas em `src/server.js` e modal de importação em `public/` |

## 6. Delta no modelo de dados

- Resumo das mudanças: Nenhuma alteração de schema; utiliza integralmente a tabela `clients` existente.

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| `POST /api/clients/import/preview` e `commit` | HTTP JSON | `_reversa_forward/002-importacao-clientes-csv/interfaces/csv-import.md` |

## 8. Plano de migração

n/a

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Arquivo CSV com BOM UTF-8 (`\uFEFF`) vindo do Excel | Médio | Alta | Remover BOM no início do texto antes de parsear cabeçalhos |
| Duplicidade interna dentro do mesmo CSV | Médio | Média | Rastrear `Set` de WhatsApps vistos durante o preview além da consulta no banco |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes unitários e de integração do importador CSV passando em `npm test`
- [ ] `legacy-impact.md` e `regression-watch.md` atualizados

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
