# Análise Técnica Consolidada — balcão (ContabilizaZap)

> Gerado pelo **Archaeologist** (Reversa) em 2026-11-27 (`doc_level: essencial`).
> Escala de confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral da Arquitetura

O sistema **ContabilizaZap** (`balcão`) é uma aplicação web monolítica em Node.js ESM (`type: module`), sem framework web externo, servida via `node:http` com persistência em SQLite (`node:sqlite` `DatabaseSync`) e interface SPA estática em HTML/CSS/JS vanilla (`public/`).

---

## Módulos Analisados

### 1. `server` (`src/server.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Roteador HTTP central (`/api/*`), guarda de sessão por cookie `balcao_session`, parsing de JSON no corpo da requisição, tratamento global de `AppError`, servidor de arquivos estáticos (`public/`) e agendador periódico horário (`setInterval` 60 min).
- **Fluxo de controle:**
  1. Se `pathname` começa com `/api/`: lê cookie `balcao_session` e resolve sessão via `getSession`.
  2. Rotas públicas: `GET /api/auth/status`, `POST /api/auth/setup`, `POST /api/auth/login`, `POST /api/auth/logout`.
  3. Demais rotas `/api/*`: exigem `session` válida; caso contrário retornam `401`.
  4. Mapeia endpoints de `dashboard`, `clients`, `templates`, `rules`, `dispatch`, `settings`, `logs`.
  5. Rotas não-API servem arquivos estáticos de `public/` com proteção contra *path traversal*.
- **Constantes:** `PORT` (env, padrão `3000`), `MIME_TYPES` (`.html`, `.css`, `.js`, `.json`, `.svg`).

### 2. `db` (`src/db.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Inicialização do SQLite (`data/balcao.sqlite` ou `:memory:`), criação idempotente de 8 tabelas e índices, migração de colunas de certificado (`ensureClientCertificateColumns`) e seed de 4 templates padrão (`seedDefaultTemplates` + `ensureRenewalTemplate`).
- **Configuração:** `PRAGMA foreign_keys = ON;`.

### 3. `auth` (`src/services/auth.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Autenticação do usuário administrativo único, hashing de senha, sessões em banco e rate limiting de login em memória.
- **Algoritmos e Regras:**
  - `hashPassword` / `verifyPassword`: `crypto.scryptSync` (salt 16 bytes hex, keylen 64 bytes) com comparação em tempo constante (`crypto.timingSafeEqual`).
  - `setupInitialUser`: bloqueia se já houver usuário (`409`); exige `username >= 3` chars e `password >= 8` chars (`400`).
  - `login`: rate limit de `5` tentativas em janela de `15` minutos por `clientKey` (`429`).
  - `getSession`: verifica expiração (`SESSION_TTL_SECONDS = 86400`) e remove sessão expirada.
  - Cookie `balcao_session`: `HttpOnly; SameSite=Lax; Path=/; Max-Age=86400` (+ `Secure` em HTTPS).

### 4. `clients` (`src/services/clients.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** CRUD de clientes de contabilidade, normalização de WhatsApp, normalização de tags e inativação lógica quando há logs vinculados.
- **Algoritmos e Regras:**
  - `normalizeWhatsapp`: remove não-dígitos, valida 10–15 dígitos, prefixa `55` automaticamente quando tem 10 ou 11 dígitos.
  - `parseTags`: aceita array ou string separada por vírgulas, normaliza em `lowercase` e remove duplicatas.
  - `deleteOrDeactivateClient`: se `dispatch_logs` possuir registros do cliente, marca `active = false` (`action: 'deactivated'`); caso contrário exclui fisicamente (`action: 'deleted'`).

### 5. `csv-import` (`src/services/csv-import.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Importação em lote de clientes via CSV com preview e commit transacional.
- **Algoritmos e Regras:**
  - Limites: `MAX_BYTES = 2 MB`, `MAX_ROWS = 2000`.
  - Remove BOM (`\uFEFF`), detecta delimitador automaticamente (`;` vs `,`), faz parse respeitando aspas duplas e escape `""`.
  - Mapeia cabeçalhos com normalização NFD (sem acento) via `HEADER_ALIASES` (`nome`/`cliente`/`name`, `empresa`/`razao_social`, `whatsapp`/`telefone`/`celular`/`fone`, `email`, `tags`).
  - Classifica cada linha em `valid`, `duplicate` (já no banco ou repetido no CSV) ou `invalid` (sem nome ou WhatsApp inválido).
  - `commitClientsCsv`: insere apenas linhas `valid` dentro de `BEGIN ... COMMIT` (com `ROLLBACK` em erro).

### 6. `certificate` (`src/services/certificate.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Leitura em memória de certificados digitais A1 (`.pfx` / `.p12`) usando `node-forge` sem persistir o arquivo nem a senha.
- **Algoritmos e Regras:**
  - Limite: `MAX_CERT_BYTES = 1 MB`.
  - Seleciona certificado folha (`!basicConstraints.cA`).
  - Extrai `CN` e `O`; aplica padrão ICP-Brasil `RAZAO SOCIAL:12345678000199` (14 dígitos = CNPJ formatado; 11 dígitos = CPF formatado), com fallback em `serialNumber`.
  - Extrai e-mail do campo `E`/`emailAddress` ou extensão `subjectAltName`.
  - Calcula `certValidUntil` (`YYYY-MM-DD`) e `expired`.

### 7. `templates` (`src/services/templates.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** CRUD de templates e interpolação segura de placeholders.
- **Algoritmos e Regras:**
  - Categorias permitidas: `maquininha`, `imposto`, `aviso`.
  - Variáveis suportadas: `nome`, `empresa`, `competencia`, `vencimento`, `tipo`.
  - `renderTemplate`: substitui `{{chave}}` sem `eval`, registra variáveis desconhecidas em `unknownVars` mantendo-as no texto e normaliza espaços horizontais múltiplos.
  - `deleteTemplate`: bloqueia exclusão (`409`) se houver regra em `reminder_rules` vinculada.

### 8. `dispatcher` (`src/services/dispatcher.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Regras automáticas mensais, disparos avulsos, alertas de renovação de Certificado A1 (manual e automático por marcos), logs e estatísticas do dashboard.
- **Fluxos e Regras:**
  - `createRule`: exige `day_of_month` entre `1` e `28`.
  - `processRulesForDate`: busca regras ativas para o dia; para cada cliente ativo (filtrado por `target_tag`), garante idempotência checando `dispatch_logs` (`rule_id`, `client_id`, `competence`, `status = 'enviado'`). Dispara WhatsApp e, se configurado, e-mail simultâneo (`sendSimultaneousEmail`).
  - `sendAdHoc`: envia mensagem customizada ou de template para `client_ids` e/ou `tag`.
  - `getExpiringCertificates`: calcula `daysRemaining` para janelas de `15`, `30` ou `60` dias; classifica urgência em `vencido` (`< 0`), `critico` (`<= 7`) ou `atencao`.
  - `processCertificateAlerts`: verifica `cert_auto_enabled` (ou `force`), compara `daysRemaining` contra marcos configurados (padrão `[30, 15, 7, 0]`) ou `expired` (`< 0`) e garante idempotência via tabela `cert_alert_dispatches`.

### 9. `provider` (`src/services/provider.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Abstração de envio WhatsApp (`LocalWhatsappProvider` gerando link `wa.me` e `EvolutionWhatsappProvider` via Evolution API v2 com timeout de 10s).
- **Resolução:** `resolveActiveProvider` seleciona `EvolutionWhatsappProvider` apenas se `provider_mode === 'evolution'` e URL, instância e API Key estiverem preenchidos; caso contrário faz fallback para `LocalWhatsappProvider`.

### 10. `smtp` (`src/services/smtp.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Cliente SMTP nativo sobre `node:net` e `node:tls` suportando `starttls`, `tls` e `none`, autenticação `AUTH LOGIN` em Base64 e assunto codificado em UTF-8 Base64.
- **Resolução:** `resolveActiveEmailProvider` retorna `SmtpEmailProvider` se `smtp_enabled`, `smtp_host` e `smtp_from` estiverem configurados.

### 11. `settings` (`src/services/settings.js`) — 🟢 CONFIRMADO
- **Responsabilidade:** Leitura/persistência de configurações em `app_settings` com mascaramento de segredos (`evolution_api_key`, `smtp_password`) em `getPublicSettings` e preservação dos segredos existentes quando omitidos no `PUT /api/settings`.

### 12. `frontend` (`public/`) — 🟡 INFERIDO (leitura parcial de `app.js` + `server.js`)
- **Responsabilidade:** SPA em HTML/CSS/JS vanilla consumindo `/api/*` via `fetch`, exibindo telas de setup/login, dashboard com alertas de certificado A1, CRUD de clientes (com importação CSV e leitura de `.pfx`/`.p12`), templates, regras automáticas, disparo avulso, histórico e configurações.

---

## Dicionário de Dados Embutido (`doc_level: essencial`) — 🟢 CONFIRMADO

| Tabela | Campos Principais | Chaves / Restrições |
|---|---|---|
| `clients` | `id`, `name`, `company`, `whatsapp`, `email`, `document`, `cert_valid_until`, `tags` (JSON), `active`, `created_at`, `updated_at` | PK `id`; `whatsapp` UNIQUE |
| `templates` | `id`, `title`, `category`, `body`, `created_at`, `updated_at` | PK `id`; `category IN ('maquininha','imposto','aviso')` |
| `reminder_rules` | `id`, `name`, `template_id`, `category`, `day_of_month`, `target_tag`, `active`, `created_at` | PK `id`; FK `template_id -> templates(id) ON DELETE CASCADE`; `day_of_month BETWEEN 1 AND 28` |
| `dispatch_logs` | `id`, `rule_id`, `client_id`, `template_id`, `category`, `competence`, `rendered_message`, `channel`, `status`, `error_message`, `sent_at` | PK `id`; FKs `rule_id` (`SET NULL`), `client_id` (`CASCADE`), `template_id` (`SET NULL`); `status IN ('agendado','enviado','falhou')`; Índice `idx_dispatch_idempotency` |
| `app_settings` | `key`, `value`, `updated_at` | PK `key` |
| `auth_users` | `id`, `username`, `password_hash`, `created_at`, `updated_at` | PK `id`; `username` UNIQUE |
| `auth_sessions` | `token`, `user_id`, `expires_at`, `created_at` | PK `token`; FK `user_id -> auth_users(id) ON DELETE CASCADE`; Índice `idx_auth_sessions_expires` |
| `cert_alert_dispatches` | `client_id`, `cert_valid_until`, `milestone`, `sent_at` | PK composta `(client_id, cert_valid_until, milestone)`; FK `client_id -> clients(id) ON DELETE CASCADE` |
