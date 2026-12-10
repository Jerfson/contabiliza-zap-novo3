---
schemaVersion: 1
generatedAt: "2026-11-27T10:12:40-03:00"
reversa:
  version: "1.3.6"
  kind: target_architecture
  producedBy: designer
---

# Target Architecture

> Arquitetura alvo em **Python 3.12+ / FastAPI** para o **balcão (ContabilizaZap)**, honrando o paradigma híbrido (`paradigm_decision.md`) e a topologia moderna (`topology_decision.md`).

## Visão Geral
O sistema alvo é uma aplicação **FastAPI** modularizada por *capabilities* e camadas limpas (`core/`, `schemas/`, `routers/`, `services/`, `agents/`). A borda HTTP usa `APIRouter`, `Depends()` e schemas **Pydantic v2**; as regras de negócio vivem em `services/` de forma desacoplada do protocolo HTTP (prontas para serem invocadas como *tools* por futuros agentes de IA); e a persistência permanece compatível com `data/balcao.sqlite`.

## Diagrama de Arquitetura (Mermaid)

```mermaid
flowchart TB
  Browser["Operador / Contador (SPA public/)"] -->|"HTTP/JSON + Cookie balcao_session"| FastAPI["FastAPI App (app/main.py)"]
  FastAPI -->|"Static Files"| Public["public/ (HTML/CSS/JS intacto)"]
  FastAPI -->|"Depends(require_session)"| Routers["app/routers/ (auth, clients, templates, dispatch, settings)"]
  Routers -->|"Validação Pydantic v2"| Schemas["app/schemas/"]
  Routers --> Services["app/services/ (4 Bounded Contexts)"]
  Scheduler["Lifespan Async Scheduler (1h)"] --> Services
  FutureAgents["app/agents/ (Futuro: LangGraph / PydanticAI)"] -.->|"Reutiliza schemas + services como Tools"| Services
  Services --> DB["app/core/db.py (SQLite data/balcao.sqlite)"]
  Services -->|"httpx AsyncClient (10s)"| Evo["Evolution API v2"]
  Services -->|"smtplib + asyncio.to_thread"| Smtp["Servidor SMTP"]
```

## Componentes

| Componente | Tipo | Responsabilidade | Origem no Legado |
|---|---|---|---|
| `app/main.py` | API / Entrypoint | Factory `create_app`, tratamento de `AppError`, estáticos `public/`, *lifespan scheduler* | `src/server.js` |
| `app/core/db.py` | DB | Conexão SQLite, DDL idempotente e seed de templates | `src/db.js` |
| `app/core/deps.py` | Infra / DI | `get_db`, `require_session`, `get_provider`, `get_email_provider` | `src/server.js` |
| `app/core/errors.py` | Infra | Exceção `AppError(message, status_code)` desacoplada | `src/services/clients.js:1-6` |
| `app/routers/*` | API | 5 routers FastAPI (`auth`, `clients`, `templates`, `dispatch`, `settings`) | `src/server.js` |
| `app/schemas/*` | Contratos | Modelos Pydantic v2 de entrada/saída (reutilizáveis por agentes) | Novo (absorve `BR-DESCARTAR-001`) |
| `app/services/*` | Serviço | Regras de negócio nos 4 Bounded Contexts | `src/services/*.js` |
| `app/agents/*` | Agentes (Futuro) | Camada reservada para agentes inteligentes de IA | Novo |

## Bounded Contexts
1. **Identidade e Acesso:** setup único, login `scrypt`, sessões `balcao_session`, rate limiting.
2. **Gestão de Clientes e Certificados:** CRUD de clientes, normalização WhatsApp/tags, importação CSV em lote, parsing `.pfx`/`.p12` em memória.
3. **Mensageria e Disparos:** templates e renderização, regras mensais (1–28), avulso, alertas A1 por marcos, logs e métricas de dashboard.
4. **Canais e Configurações:** `app_settings` com mascaramento/preservação de segredos, provedor WhatsApp (`Local` / `Evolution`) e e-mail (`SMTP`).

## Decisões Arquiteturais
| Decisão | Justificativa | Origem / Referência |
|---|---|---|
| FastAPI + Pydantic v2 + `Depends()` | Validação na borda + OpenAPI + base nativa para *tools* de agentes de IA | `paradigm_decision.md` |
| `smtplib` padrão via `asyncio.to_thread` | Substitui parser manual de sockets TCP/TLS mantendo suporte `starttls`/`tls`/`none` | `email-smtp/design.md` |
| `cryptography` (`pkcs12`) para Certificado A1 | Substitui `node-forge` com suporte moderno a PKCS#12 em memória | `certificado-a1/design.md` |
| `httpx.AsyncClient` para Evolution API v2 | Cliente HTTP assíncrono nativo com timeout 10s e mock fácil via `MockTransport` | `provedores-whatsapp/design.md` |

## Honra ao paradigma escolhido
- **Dados soltos → Pydantic (`schemas/`):** cada endpoint e futura *tool* recebe/valida modelos tipados em `app/schemas/`, eliminando `payload` não tipado (`BR-DESCARTAR-001`).
- **Repasse manual → `Depends()` (`core/deps.py`):** `get_db`, `get_provider` e `get_email_provider` são injetados declarativamente pelo FastAPI.
- **Guarda inline → `Depends(require_session)`:** routers protegidos declaram `dependencies=[Depends(require_session)]` (`BR-DESCARTAR-002`).
- **Serviços prontos para IA (`services/`):** nenhuma função de `app/services/` depende de `Request`/`Response` do FastAPI.

## Honra à topologia escolhida
A árvore de pastas materializa a **Opção 2 (Topologia moderna proposta)** de `topology_decision.md`:

```text
app/
├── __init__.py
├── main.py
├── core/
│   ├── db.py
│   ├── deps.py
│   └── errors.py
├── schemas/
│   ├── auth.py
│   ├── clients.py
│   ├── templates.py
│   ├── dispatch.py
│   └── settings.py
├── routers/
│   ├── auth.py
│   ├── clients.py
│   ├── templates.py
│   ├── dispatch.py
│   └── settings.py
├── services/
│   ├── auth.py
│   ├── clients.py
│   ├── csv_import.py
│   ├── certificate.py
│   ├── templates.py
│   ├── rules.py
│   ├── dispatcher.py
│   ├── cert_alerts.py
│   ├── provider.py
│   ├── smtp.py
│   └── settings.py
└── agents/
    └── __init__.py
```
