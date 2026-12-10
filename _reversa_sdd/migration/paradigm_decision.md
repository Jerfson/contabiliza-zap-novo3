---
schemaVersion: 1
generatedAt: "2026-11-27T10:07:40-03:00"
reversa:
  version: "1.3.6"
  kind: paradigm_decision
  producedBy: paradigm_advisor
---

# Paradigm Decision

> Decisão consciente sobre como tratar a mudança (ou ausência) de paradigma entre o legado e a stack alvo.
> Este artefato é leitura obrigatória primeiro para qualquer agente posterior e para o agente de codificação.

## Paradigma do legado detectado
- **Paradigma principal**: Procedural (com classes pontuais para provedores externos)
- **Confiança**: 🟢 CONFIRMADO
- **Evidências**:
  - Funções *top-level* em `src/services/` recebendo `db` e objetos literais (`_reversa_sdd/code-analysis.md`, `_reversa_sdd/clientes/design.md`, `_reversa_sdd/disparador/design.md`).
  - Roteamento monolítico em `src/server.js` sem container de DI nem *aggregates* (`_reversa_sdd/architecture.md`).
- **Variações observadas**:
  - `provider` e `smtp`: classes `LocalWhatsappProvider`, `EvolutionWhatsappProvider` e `SmtpEmailProvider` (`_reversa_sdd/provedores-whatsapp/design.md`, `_reversa_sdd/email-smtp/design.md`).

## Stack alvo declarada
- Linguagem: Python 3.12+
- Framework: FastAPI + Pydantic v2 + Uvicorn
- Infra: Execução local / servidor único (SQLite `data/balcao.sqlite`)

## Paradigma natural inferido
- **Paradigma**: OO com Injeção de Dependências (DI) + Schemas Pydantic
- **Justificativa**: O ecossistema FastAPI usa `APIRouter`, `Depends()` e modelos Pydantic v2 para validação, OpenAPI e exposição de *tools* para agentes de IA (LangGraph / PydanticAI).
- **Alternativas viáveis**: Procedural rico em Python (menor esforço inicial, porém sem contratos tipados nativos para agentes).

## Gap identificado
- **Severidade**: médio
- **Implicações concretas**:
  - **Dados soltos → Schemas Pydantic:** `createClient(db, payload)` (`_reversa_sdd/clientes/design.md`) recebe `dict` sem schema; em FastAPI, passa a usar modelos Pydantic na borda HTTP e nas interfaces de *tools*.
  - **Repasse manual de dependências → `Depends()`:** `src/server.js` (`_reversa_sdd/disparador/design.md`) resolve e passa `provider`/`emailProvider` manualmente; em FastAPI, `get_db`, `get_provider` e `get_email_provider` viram dependências injetáveis.
  - **Guarda de sessão em `if/else` → Dependência declarativa:** `src/server.js:146-148` (`_reversa_sdd/autenticacao/design.md`) checa sessão inline; em FastAPI, `dependencies=[Depends(require_session)]` protege routers inteiros.
  - **Serviços acoplados ao HTTP → Serviços reutilizáveis por agentes de IA:** isolar regras de negócio em `app/services/` sem depender de `Request`/`Response` para que futuros agentes possam chamá-las diretamente.

## Opções apresentadas ao usuário
1. **Adotar paradigma natural da stack** (`transformational`) — OO completo com repositórios abstratos + DI + Pydantic.
2. **Forçar paradigma similar ao legado** (`conservative`) — Funções procedurais diretas sem tipagem Pydantic forte.
3. **Híbrido** (`balanced`) — FastAPI idiomático (`APIRouter`, `Depends`, Pydantic v2) na borda HTTP e interfaces de *tools*, mantendo serviços internos enxutos diretamente sobre SQLite.

## Decisão do usuário
- **Escolha**: 3
- **Justificativa do usuário**: Equilibrar a simplicidade atual sobre SQLite com contratos tipados em Pydantic e FastAPI DI na borda, já deixando os serviços prontos para futuros agentes inteligentes de IA.
- **Decidido em**: "2026-11-27T10:07:40-03:00"

## Apetite derivado
- `derived_appetite`: balanced

## Implicações pendentes para próximos agentes
| Agente | Implicação | Como honrar |
|---|---|---|
| Curator | Regras de negócio precisam estar desacopladas de `http.IncomingMessage` | Classificar todas as regras em `_reversa_sdd/` preservando contratos de entrada/saída |
| Strategist | Transição paralela sem quebrar o Node.js atual | Propor estratégia incremental/paralela mantendo compatibilidade com `data/balcao.sqlite` e `public/` |
| Designer | Borda tipada com Pydantic + `Depends()` e serviços enxutos em `app/services/` | Desenhar topologia modular Python (`routers/`, `schemas/`, `services/`) pronta para *tools* de IA |
| Inspector | Paridade de contratos `/api/*` e comportamento idempotente | Gerar specs de paridade cobrindo auth, clientes, CSV, certificado A1, regras, avulso e settings |
