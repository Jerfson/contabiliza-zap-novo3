---
schema_version: 1
id: BUG-20261130-EV40
display_number: 2
title: Criação de instância na Evolution API local falha com HTTP 400 por falta de DATABASE_SAVE_DATA_INSTANCE=true
status: resolved
phase: observing
severity: high
priority: P1
created: 2026-11-30
updated: 2026-11-30
express: true

origin:
  type: manual-report
  external_ref: null

area: provedores-whatsapp
module: runtime-local
feature: evolution-api-qrcode
labels: [spec-gap]

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "1/1"
  suspected_triggers: []

blocking: []
relationships:
  - bug: BUG-20261130-EV50
    type: related-to
    state: proposed
    evidence: []

traceability:
  specs:
    - "_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02"
  affected_code:
    - app/services/runtime_manager.py
  root_cause:
    state: confirmed
    hypothesis: "LocalRuntimeManager.start() não definia DATABASE_SAVE_DATA_INSTANCE=true no ambiente da Evolution API v2.2.3, fazendo defineAuthState() retornar undefined."
    causal_path:
      - "LocalRuntimeManager.start() iniciava node.exe dist/main.js sem DATABASE_SAVE_DATA_INSTANCE=true"
      - "Com Redis e Provider desabilitados e DATABASE_SAVE_DATA_INSTANCE != 'true', defineAuthState() em whatsapp.baileys.service.ts retornava undefined"
      - "createClient() tentava ler authState.state e lançava TypeError, retornando HTTP 400 em POST /instance/create"
    evidence:
      - ref: evidence/reproduction.md
        observation: "POST /instance/create retornou HTTP 400 com TypeError: Cannot read properties of undefined (reading 'state')"
      - ref: fix/CHG-002.diff
        observation: "Após adicionar DATABASE_SAVE_DATA_INSTANCE=true, POST /instance/create retornou HTTP 201 com QR Code (13258 bytes)"
    code_refs:
      - file: app/services/runtime_manager.py
        symbol: LocalRuntimeManager.start
  reproduction_tests:
    - "tests_py/test_runtime_manager.py::test_runtime_manager_start_runs_prisma_db_push_before_evolution"
  regression_tests:
    - "tests_py/test_runtime_manager.py::test_provision_local_secrets_generates_strong_encrypted_keys"
    - "tests_py/test_runtime_manager.py::test_runtime_manager_no_runtime_returns_external_or_dev"
    - "tests_py/test_runtime_manager.py::test_runtime_manager_stop_terminates_processes"
    - "tests_py/test_runtime_manager.py::test_runtime_manager_start_runs_prisma_db_push_before_evolution"

spec_verdict: spec-gap

change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_runtime_manager.py
    purpose: "Valida que DATABASE_SAVE_DATA_INSTANCE=true é passado no env do processo Evolution API"
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: app/services/runtime_manager.py
    purpose: "Define DATABASE_SAVE_DATA_INSTANCE=true e flags de persistência no env da Evolution API"
    diff: fix/CHG-002.diff
  - id: CHG-003
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md
    purpose: "Adendo aditivo RF-RUNTIME-02 especificando persistência de sessão Baileys"
    diff: null

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Criação de instância na Evolution API local falha com HTTP 400 por falta de DATABASE_SAVE_DATA_INSTANCE=true

## Summary
Ao clicar em **Conectar WhatsApp (QR Code)**, `POST /instance/create` na Evolution API v2.2.3 local falhava com HTTP 400 porque `DATABASE_SAVE_DATA_INSTANCE=true` não era passado nas variáveis de ambiente do processo Node.js.

## Expected Behavior
Conforme especificado no adendo `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02`, ao iniciar a Evolution API v2 local sem Redis, `LocalRuntimeManager.start()` deve configurar `DATABASE_SAVE_DATA_INSTANCE=true` para que a sessão Baileys seja persistida no PostgreSQL portátil e `POST /instance/create` gere o QR Code.

## Actual Behavior
`POST /instance/create` retornava HTTP 400 com `TypeError: Cannot read properties of undefined (reading 'state')`.

## Steps to Reproduce
1. Iniciar o desktop com `runtime/` presente e PostgreSQL portátil com schema aplicado.
2. Clicar em **Conectar WhatsApp (QR Code)** em **Configurações**.

## Evidence
- `evidence/reproduction.md`

## Suspected Area
`app/services/runtime_manager.py` (`LocalRuntimeManager.start`).

## Acceptance Criteria
- `LocalRuntimeManager.start()` define `DATABASE_SAVE_DATA_INSTANCE=true` no `env` da Evolution API.
- `POST /instance/create` cria a instância `contabilizazap` e retorna QR Code sem HTTP 400.

## Traceability
- **Specs:** `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02`
- **Affected code:** `app/services/runtime_manager.py`
- **Root cause:** Ausência de `DATABASE_SAVE_DATA_INSTANCE=true` em `env` (`confirmed`).

## Resolution
- **Root cause:** `confirmed` (ausência de `DATABASE_SAVE_DATA_INSTANCE=true` em `env`).
- **Veredito de spec:** `spec-gap` (aprovado por `jerf-dev`, adendo gerado em `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md`).
- **Resolution kind:** `fixed` (`closure.policy: local-software`, `closure.satisfied: true`).

### Change Set
| ID | Tipo | Artefato | Propósito | Diff |
|---|---|---|---|---|
| CHG-001 | test | `tests_py/test_runtime_manager.py` | Asserção de `DATABASE_SAVE_DATA_INSTANCE=true` no `env` | `fix/CHG-001.diff` |
| CHG-002 | code | `app/services/runtime_manager.py` | Inclusão das flags `DATABASE_SAVE_DATA_*` no `env` | `fix/CHG-002.diff` |
| CHG-003 | specification | `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md` | Adendo aditivo `RF-RUNTIME-02` | N/A (novo arquivo) |

### Prova dos testes (vermelho -> verde)
- **Vermelho (antes da correção):** `python -m pytest tests_py/test_runtime_manager.py -q` -> `...F [100%]`
- **Verde (após a correção):** `python -m pytest tests_py -q` -> `32 passed [100%]`
- **Validação real:** `POST /instance/create` -> `STATUS: 201`, `HAS_QR: True`, `QR_LEN: 13258`

## Agent Notes
- Severidade `high` e prioridade `P1` assumidas na rota expressa.
- `change_risk`: baixa (adição de variáveis de ambiente no `LocalRuntimeManager.start`).
