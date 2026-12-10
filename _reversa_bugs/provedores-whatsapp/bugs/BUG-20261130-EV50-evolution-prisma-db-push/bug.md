---
schema_version: 1
id: BUG-20261130-EV50
display_number: 1
title: Evolution API local retorna HTTP 500 por ausência de schema Prisma no PostgreSQL portátil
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
relationships: []

traceability:
  specs:
    - "_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md#RF-RUNTIME-01"
  affected_code:
    - app/services/runtime_manager.py
  root_cause:
    state: confirmed
    hypothesis: "LocalRuntimeManager.start() iniciava o PostgreSQL portátil e a Evolution API v2 sem aplicar o schema Prisma (prisma db push) no banco recém-criado."
    causal_path:
      - "LocalRuntimeManager._start_postgres() inicializa e sobe o PostgreSQL portátil em 127.0.0.1"
      - "LocalRuntimeManager.start() iniciava node.exe dist/main.js apontando DATABASE_CONNECTION_URI para o banco vazio"
      - "Ao clicar em Conectar WhatsApp (QR Code), a Evolution API executava prisma.instance.findMany() e retornava HTTP 500 porque as tabelas não existiam"
    evidence:
      - ref: evidence/reproduction.md
        observation: "GET http://127.0.0.1:8080/instance/fetchInstances retornou HTTP 500 com mensagem The table (not available) does not exist in the current database"
      - ref: fix/CHG-002.diff
        observation: "Após aplicar prisma db push em _ensure_evolution_schema(), GET /instance/fetchInstances retornou HTTP 200 []"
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
    purpose: "Teste de reprodução e regressão garantindo execução de prisma db push antes de iniciar Evolution API"
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: app/services/runtime_manager.py
    purpose: "Executar prisma db push no PostgreSQL portátil antes de iniciar node.exe dist/main.js"
    diff: fix/CHG-002.diff
  - id: CHG-003
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md
    purpose: "Adendo aditivo especificando provisionamento do schema Prisma no runtime local"
    diff: null

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Evolution API local retorna HTTP 500 por ausência de schema Prisma no PostgreSQL portátil

## Summary
Ao tentar conectar o WhatsApp via QR Code usando o runtime local embutido (PostgreSQL portátil + Evolution API v2), a Evolution API retornava HTTP 500 porque o banco PostgreSQL recém-inicializado não possuía as tabelas do schema Prisma criadas.

## Expected Behavior
Conforme especificado no adendo `_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md#RF-RUNTIME-01` (adicionado por `spec-gap`), ao iniciar o runtime local com PostgreSQL portátil, o `LocalRuntimeManager` deve aplicar o schema Prisma antes de iniciar o processo Node.js da Evolution API v2.

## Actual Behavior
A Evolution API respondia HTTP 500 com erro de Prisma indicando que a tabela não existia no banco atual (`The table (not available) does not exist in the current database`).

## Steps to Reproduce
1. Iniciar o aplicativo desktop com `runtime/` presente e banco `pgsql_data` novo.
2. Abrir a aba **Configurações** com provedor `Evolution API` (`http://127.0.0.1:8080`).
3. Clicar em **Conectar WhatsApp (QR Code)**.

## Evidence
- `evidence/reproduction.md`

## Suspected Area
`app/services/runtime_manager.py` (`LocalRuntimeManager.start`, `_start_postgres`).

## Acceptance Criteria
- `LocalRuntimeManager` aplica o schema Prisma da Evolution API no PostgreSQL portátil antes de iniciar `node.exe dist/main.js`.
- Testes de reprodução e regressão passam.
- `Conectar WhatsApp (QR Code)` não retorna HTTP 500 por ausência de tabelas.

## Traceability
- **Specs:** `_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md#RF-RUNTIME-01`
- **Affected code:** `app/services/runtime_manager.py`
- **Root cause:** `LocalRuntimeManager.start` não executava `prisma db push` no PostgreSQL portátil antes de subir a Evolution API (`confirmed`).

## Resolution
- **Root cause:** `confirmed` (`LocalRuntimeManager.start` não executava `prisma db push` antes de subir `node.exe dist/main.js`).
- **Veredito de spec:** `spec-gap` (aprovado por `jerf-dev`, adendo gerado em `_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md`).
- **Resolution kind:** `fixed` (`closure.policy: local-software`, `closure.satisfied: true`).

### Change Set
| ID | Tipo | Artefato | Propósito | Diff |
|---|---|---|---|---|
| CHG-001 | test | `tests_py/test_runtime_manager.py` | Teste de reprodução e regressão para `prisma db push` | `fix/CHG-001.diff` |
| CHG-002 | code | `app/services/runtime_manager.py` | Método `_ensure_evolution_schema` chamado em `start()` | `fix/CHG-002.diff` |
| CHG-003 | specification | `_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md` | Adendo aditivo `RF-RUNTIME-01` | N/A (novo arquivo) |

### Prova dos testes (vermelho -> verde)
- **Vermelho (antes da correção):** `python -m pytest tests_py/test_runtime_manager.py -q` -> `...F [100%]`
- **Verde (após a correção):** `python -m pytest tests_py -q` -> `32 passed [100%]`
- **Validação real:** `LocalRuntimeManager.start(db)` + `GET /instance/fetchInstances` -> `HTTP 200 []`

## Agent Notes
- Severidade `high` e prioridade `P1` assumidas na rota expressa.
- `change_risk`: baixa (alteração cirúrgica e idempotente em `LocalRuntimeManager`).
