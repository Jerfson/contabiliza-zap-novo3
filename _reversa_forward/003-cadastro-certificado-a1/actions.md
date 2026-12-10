# Actions: Cadastro de Cliente via Certificado Digital A1

> Identificador: `003-cadastro-certificado-a1`
> Data: `2026-11-23`
> Roadmap: `_reversa_forward/003-cadastro-certificado-a1/roadmap.md`

## Resumo

| Métrica | Valor |
|---|---|
| Total de ações | 8 |
| Paralelizáveis (`[//]`) | 3 |
| Maior cadeia de dependência | 5 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T001 | Instalar dependência `node-forge` no `package.json` | - | - | `package.json` | 🟡 | `[X]` |
| T002 | Adicionar migração idempotente das colunas `document` e `cert_valid_until` na tabela `clients` em `src/db.js` | - | `[//]` | `src/db.js` | 🟡 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T003 | Atualizar `src/services/clients.js` para ler e persistir `document` e `cert_valid_until` no CRUD e busca | T002 | - | `src/services/clients.js` | 🟡 | `[X]` |
| T004 | Criar `src/services/certificate.js` para extrair nome, empresa, CNPJ/CPF, e-mail e validade de `.pfx`/`.p12` em memória | T001 | `[//]` | `src/services/certificate.js` | 🟡 | `[X]` |

## Fase 3, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T005 | Criar `tests/certificate.test.js` gerando `.pfx` em memória para testar extração de e-CNPJ, erro de senha e persistência | T003, T004 | `[//]` | `tests/certificate.test.js` | 🟡 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|---|---|---|---|---|---|---|
| T006 | Adicionar rota `POST /api/clients/parse-certificate` em `src/server.js` | T004 | - | `src/server.js` | 🟡 | `[X]` |
| T007 | Adicionar botão "Cadastrar via Certificado A1", modal de upload/senha e campos `CNPJ/CPF` e `Validade Cert.` em `public/index.html` | T006 | - | `public/index.html` | 🟡 | `[X]` |
| T008 | Implementar leitura do arquivo `.pfx`/`.p12`, pré-preenchimento do modal de cliente e exibição de documento/validade na tabela em `public/app.js` | T007 | - | `public/app.js` | 🟡 | `[X]` |

## Notas de execução

- Todas as 8 ações executadas com sucesso; `npm test` passou 11/11 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-23 | Todas as 8 ações concluídas por `/reversa-coding` | reversa |
