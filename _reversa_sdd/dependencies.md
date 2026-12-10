# Dependências do Sistema Legado — balcão (ContabilizaZap)

> Gerado pelo **Scout** (Reversa) em 2026-11-27.

## Gerenciador de Pacotes

- **Gerenciador:** `npm` (lockfile: `package-lock.json`)
- **Manifesto:** [package.json](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/package.json)

## Dependências de Produção (`dependencies`)

| Pacote | Versão | Uso identificado |
|---|---|---|
| `node-forge` | `^1.4.4` | Parsing em memória de certificados digitais A1 (`.pfx` / `.p12` PKCS#12 / X.509) em `src/services/certificate.js` |

## Dependências de Desenvolvimento (`devDependencies`)

Nenhuma declarada.

## Módulos Nativos do Node.js Utilizados

| Módulo | Uso |
|---|---|
| `node:http` | Servidor HTTP e API REST em `src/server.js` |
| `node:sqlite` | Persistência SQLite (`DatabaseSync`) em `src/db.js` |
| `node:crypto` | Hashing `scrypt`, tokens de sessão e `timingSafeEqual` em `src/services/auth.js` |
| `node:net` / `node:tls` | Cliente SMTP direto (STARTTLS / TLS) em `src/services/smtp.js` |
| `node:fs` / `node:path` / `node:url` | Arquivos estáticos, criação de diretório `data/` e resolução de caminhos |
| `node:test` | Suíte de testes automatizados em `tests/*.test.js` |

## Integrações Externas

1. **Evolution API v2** (WhatsApp via HTTP `fetch` em `src/services/provider.js`)
2. **Servidor SMTP externo** (e-mail via `net`/`tls` em `src/services/smtp.js`)
