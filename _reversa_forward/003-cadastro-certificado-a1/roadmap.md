# Roadmap: Cadastro de Cliente via Certificado Digital A1

> Identificador: `003-cadastro-certificado-a1`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/003-cadastro-certificado-a1/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Como o binário `openssl` não está disponível no PATH do ambiente Windows, utilizaremos `node-forge` (biblioteca JavaScript pura para PKCS#12/X.509, sem compilação nativa) em `src/services/certificate.js` para ler arquivos `.pfx`/`.p12` inteiramente em memória a partir de `base64` enviado via JSON, extrair `name`, `company`, `document` (CNPJ/CPF), `email` e `cert_valid_until`, e descartar o buffer e a senha imediatamente. No banco (`src/db.js`), adicionaremos as colunas opcionais `document` e `cert_valid_until` à tabela `clients` via migração idempotente. Na UI (`public/`), o botão **"Cadastrar via Certificado A1"** abre um modal de leitura que pré-preenche o modal **Novo Cliente**.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|---|---|---|
| I. Segurança e zero retenção | Arquivo `.pfx`/`.p12` e senha processados só em memória e nunca gravados em disco ou banco | respeita |
| II. Portabilidade no Windows | `node-forge` é JS puro (zero `node-gyp` / zero dependência de OpenSSL no SO) | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|---|---|---|---|---|
| D-01 | Usar `node-forge` para parse PKCS#12/X.509 em memória | OpenSSL CLI ausente no ambiente; `node:crypto.X509Certificate` não abre `.pfx`/PKCS#12 diretamente | Exigir OpenSSL instalado ou `openssl-pkcs12` nativo | 🟡 |
| D-02 | Enviar `.pfx` em Base64 dentro de JSON (`POST /api/clients/parse-certificate`) com limite de 1 MB | Mantém `readJsonBody` existente sem parser multipart | `multipart/form-data` manual | 🟡 |
| D-03 | Migração idempotente `ALTER TABLE clients ADD COLUMN ...` em `src/db.js` | Preserva dados já existentes em `data/balcao.sqlite` sem recriar o banco | Recriar tabela perdendo clientes | 🟡 |

## 4. Premissas

- Nenhuma `[DÚVIDA]` pendente (todas resolvidas no `/reversa-clarify`).

## 5. Delta arquitetural

| Componente | Arquivo de origem | Tipo de mudança | Resumo |
|---|---|---|---|
| `client-management` | `_reversa_sdd/sdd/client-management.md` | regra-alterada | Novo `src/services/certificate.js`, migração em `src/db.js`, campos em `clients.js`, rota em `server.js` e modal na UI |

## 6. Delta no modelo de dados

- Resumo das mudanças: Adição das colunas `document TEXT NOT NULL DEFAULT ''` e `cert_valid_until TEXT NOT NULL DEFAULT ''` na tabela `clients`.
- Detalhe completo em: `_reversa_forward/003-cadastro-certificado-a1/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|---|---|---|
| `POST /api/clients/parse-certificate` | HTTP JSON | `_reversa_forward/003-cadastro-certificado-a1/interfaces/certificate-parse.md` |

## 8. Plano de migração

1. Em `src/db.js`, inspecionar `PRAGMA table_info(clients)` e executar `ALTER TABLE clients ADD COLUMN ...` apenas se `document` ou `cert_valid_until` não existirem.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Variações de formato no `CN` ou extensões ICP-Brasil | Médio | Média | Suportar `CN=NOME:DOC`, `serialNumber` e OIDs ICP-Brasil `2.16.76.1.3.3` (CNPJ) / `2.16.76.1.3.1` (CPF) |
| Senha incorreta ou `.pfx` corrompido | Baixo | Alta | Capturar erro de decriptação PKCS#12 e retornar HTTP 400 amigável |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] Testes automatizados (incluindo geração e leitura de `.pfx` real em memória nos testes) passando em `npm test`

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
