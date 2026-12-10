# Legacy Impact: 003-cadastro-certificado-a1

> Feature greenfield sobre base criada por `/reversa-new` (âncora: `prd.md` + specs SDD).
> Data: `2026-11-23`
> Política de edição: `allowLegacyEdits: true`, `allowedPaths: ["package.json", "README.md", "src/**", "public/**", "tests/**", "data/**"]`

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `package.json` | Infraestrutura | `regra-nova` | LOW | Adição de `node-forge` para leitura PKCS#12 em memória |
| `src/db.js` | `client-management` | `delta-de-dados` | MEDIUM | Migração idempotente das colunas `document` e `cert_valid_until` |
| `src/services/clients.js` | `client-management` | `regra-nova` | MEDIUM | Suporte a `document` e `cert_valid_until` no CRUD e busca |
| `src/services/certificate.js` | `client-management` | `componente-novo` | HIGH | Extração de metadados de `.pfx`/`.p12` sem retenção de arquivo/senha |
| `tests/certificate.test.js` | `client-management` | `componente-novo` | LOW | Testes automatizados de extração A1 e erro de senha |
| `src/server.js` | `client-management` | `regra-nova` | MEDIUM | Novo endpoint `POST /api/clients/parse-certificate` |
| `public/index.html` | `client-management` | `regra-nova` | LOW | Botão "Certificado A1", modal de senha/arquivo e campos no modal de cliente |
| `public/app.js` | `client-management` | `regra-nova` | MEDIUM | Leitura em Base64, pré-preenchimento e coluna CNPJ/CPF/Validade |

## Preservadas

- N/A (regras existentes de clientes, templates e lembretes preservadas integralmente).

## Modificadas

- N/A.
