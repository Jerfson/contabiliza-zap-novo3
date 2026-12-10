# Legacy Impact: 005-integracao-evolution-api

> Feature greenfield sobre base criada por `/reversa-new` (âncora: `prd.md` + specs SDD).
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `src/db.js` | `reminder-dispatcher` | `delta-de-dados` | MEDIUM | Criação da tabela `app_settings` |
| `src/services/settings.js` | `reminder-dispatcher` | `componente-novo` | MEDIUM | Leitura mascarada e atualização de configurações |
| `src/services/provider.js` | `reminder-dispatcher` | `regra-nova` | HIGH | `EvolutionWhatsappProvider` (envio + teste de conexão) e `resolveActiveProvider` |
| `tests/evolution.test.js` | `reminder-dispatcher` | `componente-novo` | LOW | Testes automatizados com mock de `fetch` |
| `src/server.js` | `reminder-dispatcher` | `regra-nova` | MEDIUM | Rotas `/api/settings*` e resolução dinâmica de provedor |
| `public/index.html` | `reminder-dispatcher` | `regra-nova` | LOW | Aba **Configurações** no menu e formulário |
| `public/app.js` | `reminder-dispatcher` | `regra-nova` | MEDIUM | Integração de carregamento, salvamento e teste de conexão |

## Preservadas

- N/A.

## Modificadas

- N/A.
