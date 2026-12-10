# Arquitetura do Sistema — balcão (ContabilizaZap)

> Gerado pelo **Architect** (Reversa) em 2026-11-27 (`doc_level: essencial`).
> Escala de confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral Arquitetural — 🟢 CONFIRMADO

O **ContabilizaZap** segue uma arquitetura **monolítica em camadas simples** executada em processo único Node.js:

1. **Camada de Apresentação (`public/`):** SPA estática em HTML/CSS/JS vanilla servida diretamente pelo servidor HTTP.
2. **Camada HTTP / API (`src/server.js`):** Servidor `node:http` responsável por roteamento REST (`/api/*`), autenticação por cookie de sessão, tratamento de `AppError` e agendamento periódico em memória (`setInterval` a cada 1 hora).
3. **Camada de Serviços (`src/services/`):** Módulos de domínio independentes (`auth`, `clients`, `csv-import`, `certificate`, `templates`, `dispatcher`, `provider`, `smtp`, `settings`).
4. **Camada de Persistência (`src/db.js`):** SQLite embarcado (`data/balcao.sqlite`) via `node:sqlite`.

---

## C4 — Contexto (Nível 1) — 🟢 CONFIRMADO

> Diagrama completo também disponível em [c4-context.md](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/_reversa_sdd/c4-context.md).

```mermaid
flowchart LR
  User["Operador / Contador (Navegador)"] -->|HTTP/JSON + Cookie| App["ContabilizaZap (Node.js + SQLite)"]
  App -->|HTTPS REST (apikey)| Evo["Evolution API v2 (WhatsApp)"]
  App -->|SMTP / STARTTLS / TLS| Smtp["Servidor SMTP"]
  App -->|Links wa.me| WaWeb["WhatsApp Web / App"]
```

---

## Modelo de Dados (ERD Embutido) — 🟢 CONFIRMADO

```mermaid
erDiagram
  clients ||--o{ dispatch_logs : "recebe"
  clients ||--o{ cert_alert_dispatches : "possui alertas"
  templates ||--o{ reminder_rules : "define mensagem"
  templates ||--o{ dispatch_logs : "referenciado em"
  reminder_rules ||--o{ dispatch_logs : "origina"
  auth_users ||--o{ auth_sessions : "abre"

  clients {
    int id PK
    text name
    text company
    text whatsapp UK
    text email
    text document
    text cert_valid_until
    text tags
    int active
  }
  templates {
    int id PK
    text title
    text category
    text body
  }
  reminder_rules {
    int id PK
    text name
    int template_id FK
    text category
    int day_of_month
    text target_tag
    int active
  }
  dispatch_logs {
    int id PK
    int rule_id FK
    int client_id FK
    int template_id FK
    text category
    text competence
    text rendered_message
    text channel
    text status
    text sent_at
  }
  cert_alert_dispatches {
    int client_id PK,FK
    text cert_valid_until PK
    text milestone PK
    text sent_at
  }
  app_settings {
    text key PK
    text value
  }
  auth_users {
    int id PK
    text username UK
    text password_hash
  }
  auth_sessions {
    text token PK
    int user_id FK
    text expires_at
  }
```

---

## Integrações Externas — 🟢 CONFIRMADO

| Integração | Protocolo / Formato | Timeout | Fallback |
|---|---|---|---|
| **Evolution API v2** | HTTP/HTTPS JSON (`GET /instance/connectionState/{instance}`, `POST /message/sendText/{instance}`) com header `apikey` | 10s (`AbortSignal.timeout`) | `LocalWhatsappProvider` (link `wa.me`) |
| **Servidor SMTP** | TCP / TLS / STARTTLS (`EHLO`, `AUTH LOGIN`, `MAIL FROM`, `RCPT TO`, `DATA`) | 10s | Opcional (`smtp_enabled = false`) |

---

## Dívidas Técnicas Identificadas

1. **Roteamento monolítico em `src/server.js` (🟢):** Todas as rotas `/api/*` ficam em um único callback `if/else` de ~230 linhas, dificultando modularização e documentação OpenAPI automática.
2. **Rate limit e agendador em memória (🟢):** `loginAttempts` e `setInterval` ficam na memória do processo; reinícios zeram tentativas e não há suporte multi-instância.
3. **Cliente SMTP manual em `net`/`tls` (🟢):** Implementação própria de protocolo SMTP aumenta superfície de manutenção frente a bibliotecas consolidadas.
4. **Segredos em texto claro em `app_settings` (🟡):** `evolution_api_key` e `smtp_password` são mascarados na API pública, mas armazenados sem criptografia em repouso no SQLite.
5. **Dependência experimental `node:sqlite` (🟡):** Utiliza API recente do Node.js para SQLite síncrono.
