---
schemaVersion: 1
generatedAt: "2026-11-27T10:15:00-03:00"
reversa:
  version: "1.3.6"
  kind: handoff
  producedBy: orchestrator
---

# Handoff de Migração — balcão (Node.js → Python + FastAPI)

> **Leitura obrigatória primeiro:**
> 1. [paradigm_decision.md](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/_reversa_sdd/migration/paradigm_decision.md) — decide o **como pensar** (Híbrido: FastAPI + Pydantic v2 + `Depends()` na borda, serviços enxutos sobre SQLite).
> 2. [topology_decision.md](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/_reversa_sdd/migration/topology_decision.md) — decide o **como organizar a árvore** (`app/core/`, `app/schemas/`, `app/routers/`, `app/services/`, `app/agents/`).

---

## Artefatos Produzidos

| Artefato | Responsável | Caminho |
|---|---|---|
| Brief da Migração | Orchestrator | `_reversa_sdd/migration/migration_brief.md` |
| Decisão de Paradigma | Paradigm Advisor | `_reversa_sdd/migration/paradigm_decision.md` |
| Regras de Negócio Alvo | Curator | `_reversa_sdd/migration/target_business_rules.md` |
| Log de Descartes | Curator | `_reversa_sdd/migration/discard_log.md` |
| Estratégia de Migração | Strategist | `_reversa_sdd/migration/migration_strategy.md` |
| Registro de Riscos | Strategist | `_reversa_sdd/migration/risk_register.md` |
| Plano de Cutover | Strategist | `_reversa_sdd/migration/cutover_plan.md` |
| Decisão de Topologia | Designer (Fase 1) | `_reversa_sdd/migration/topology_decision.md` |
| Arquitetura Alvo | Designer (Fase 2) | `_reversa_sdd/migration/target_architecture.md` |
| Modelo de Domínio Alvo | Designer (Fase 2) | `_reversa_sdd/migration/target_domain_model.md` |
| Modelo de Dados Alvo | Designer (Fase 2) | `_reversa_sdd/migration/target_data_model.md` |
| Plano de Migração de Dados | Designer (Fase 2) | `_reversa_sdd/migration/data_migration_plan.md` |
| Decisão de Telas (`skipped`) | Screen Translator | `_reversa_sdd/migration/screen_modernization_decision.md` |
| Specs de Paridade + Gherkin | Inspector | `_reversa_sdd/migration/parity_specs.md`, `_reversa_sdd/migration/parity_tests/*.feature` |
| Log de Ambiguidades | Orchestrator | `_reversa_sdd/migration/ambiguity_log.md` |

## Itens Referidos à Codificação
- Garantir compatibilidade binária/parâmetros do hash `scrypt` (`n=16384, r=8, p=1, dklen=64, salt=utf8`) com `auth_users` existente em `data/balcao.sqlite`.
- Manter os serviços em `app/services/` independentes de `Request`/`Response` do FastAPI para futura exposição como *tools* de agentes de IA em `app/agents/`.

## Próximos Passos para o Agente de Codificação
1. Configurar ambiente Python 3.12+ (`requirements.txt` / `pyproject.toml`: `fastapi`, `uvicorn[standard]`, `pydantic`, `httpx`, `cryptography`, `pytest`).
2. Criar a árvore `app/` (`core/`, `schemas/`, `routers/`, `services/`, `agents/`) mantendo `src/`, `tests/`, `public/`, `package.json` e `data/` intactos.
3. Implementar bottom-up: `core/` (`errors.py`, `db.py`, `deps.py`) → `schemas/` → `services/` → `routers/` → `main.py` (servindo `public/` e agendador horário).
4. Traduzir os cenários Gherkin de `_reversa_sdd/migration/parity_tests/*.feature` para testes `pytest` em `tests_py/` e validar 100% de aprovação.
5. Executar o cutover conforme `_reversa_sdd/migration/cutover_plan.md`.
