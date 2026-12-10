---
schema_version: 1
id: BUG-20261201-RP4M
display_number: 4
title: Instância órfã do PostgreSQL em pgsql_data impede reinicialização do runtime local
status: resolved
phase: resolved
severity: medium
priority: P2
created: 2026-12-01
updated: 2026-12-01
express: true

origin:
  type: manual-report
  external_ref: null

area: empacotamento-desktop
module: runtime-local
feature: unclassified
labels: []

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "1/1"
  suspected_triggers:
    - "Encerramento do desktop.py sem acionar runtime_mgr.stop()"

blocking: []

relationships: []

traceability:
  specs:
    - "_reversa_sdd/addenda/016-distribuicao-local-segura.md#resumo-da-entrega"
  affected_code:
    - "app/services/runtime_manager.py"
    - "app/desktop.py"
  root_cause:
    state: confirmed
    hypothesis: "Quando webview.start() encerrava sem state['quitting'] == True, desktop.py pulava runtime_mgr.stop() no bloco finally, deixando o processo postgres.exe órfão em pgsql_data; na próxima inicialização, pg_ctl.exe start falhava com exit status 1."
    causal_path:
      - "app/desktop.py: finally condicionava runtime_mgr.stop() a state['quitting']"
      - "postgres.exe permanecia ativo segurando pgsql_data/postmaster.pid"
      - "app/services/runtime_manager.py: _start_postgres executava pg_ctl.exe start sem verificar pg_ctl.exe status"
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "Erro exibido no diálogo de inicialização: pg_ctl.exe -D .../pgsql_data start retornou exit status 1 enquanto postgres.exe anterior estava ativo."
    code_refs:
      - file: "app/desktop.py"
        symbol: "main"
      - file: "app/services/runtime_manager.py"
        symbol: "LocalRuntimeManager._start_postgres"
  reproduction_tests:
    - "tests_py/test_runtime_manager.py::test_start_postgres_stops_orphaned_instance_before_start"
  regression_tests:
    - "tests_py/test_runtime_manager.py::test_start_postgres_stops_orphaned_instance_before_start"

spec_verdict: spec-correta

change_risk:
  classification: baixa
  reasons:
    - "Alteração restrita ao ciclo de subida/encerramento local em runtime_manager.py e desktop.py"
    - "Sem impacto em contrato HTTP, schema de banco ou dados persistidos"

change_set:
  - id: CHG-001
    kind: code
    artifact: app/services/runtime_manager.py
    purpose: "Verificar pg_ctl status e encerrar instância órfã do PostgreSQL antes de iniciar"
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: app/desktop.py
    purpose: "Garantir parada de runtime_mgr e servidor Uvicorn no bloco finally"
    diff: fix/CHG-002.diff

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Instância órfã do PostgreSQL em pgsql_data impede reinicialização do runtime local

## Summary

Ao reiniciar o aplicativo desktop após um encerramento em que o PostgreSQL portátil permaneceu ativo em `pgsql_data`, `pg_ctl.exe start` falhava com código de saída 1 e impedia a abertura do sistema.

## Expected Behavior

Conforme `_reversa_sdd/addenda/016-distribuicao-local-segura.md`, o `LocalRuntimeManager` deve gerenciar o ciclo completo do PostgreSQL portátil em `127.0.0.1` e o `desktop.py` deve encerrar o runtime ao finalizar, recuperando-se de forma limpa caso exista uma instância órfã em `pgsql_data`.

## Actual Behavior

Se uma instância órfã do `postgres.exe` estivesse ativa em `C:\Users\jerfs\AppData\Local\ContabilizaZap\pgsql_data`, `LocalRuntimeManager._start_postgres()` executava `pg_ctl.exe start` diretamente e falhava com `returned non-zero exit status 1`.

## Steps to Reproduce

1. Iniciar o `desktop.py` deixando o `postgres.exe` ativo em `pgsql_data`.
2. Encerrar o processo Python sem passar por `on_exit` (ou deixar `state['quitting']` falso no `finally`).
3. Abrir o aplicativo novamente: `pg_ctl.exe -D .../pgsql_data start` falha com exit status 1.

## Evidence

- Relato original: `../../intake/relato-20261201-0828.md`
- Cápsula de reprodução: `evidence/reproduction.md`

## Suspected Area

- `app/services/runtime_manager.py` (`LocalRuntimeManager._start_postgres`)
- `app/desktop.py` (`main`)

## Acceptance Criteria

1. `_start_postgres` detecta instância órfã via `pg_ctl.exe status` e executa `stop -m fast` antes de iniciar.
2. `desktop.py` sempre encerra `runtime_mgr.stop()` e `server.should_exit = True` no `finally`.
3. Testes automatizados em `tests_py/test_runtime_manager.py` cobrem a detecção e o encerramento de instância órfã.

## Traceability

- Spec: `_reversa_sdd/addenda/016-distribuicao-local-segura.md#resumo-da-entrega`
- Código afetado: `app/services/runtime_manager.py`, `app/desktop.py`

## Resolution

- **Causa raiz (`confirmed`):** `app/desktop.py` condicionava `runtime_mgr.stop()` a `state["quitting"]` no bloco `finally`, permitindo que o `postgres.exe` permanecesse ativo em `pgsql_data`; na inicialização seguinte, `LocalRuntimeManager._start_postgres()` executava `pg_ctl.exe start` sem verificar `pg_ctl.exe status`.
- **Veredito de spec aprovado:** `spec-correta` (`_reversa_sdd/addenda/016-distribuicao-local-segura.md`).
- **Resolution kind:** `fixed`
- **Closure policy (`local-software`):** satisfeita (`36 passed` em `pytest -p no:cacheprovider -v`).

| Change | Tipo | Artefato | Propósito | Diff |
| :--- | :--- | :--- | :--- | :--- |
| CHG-001 | code | `app/services/runtime_manager.py` | Verificar `pg_ctl status` e encerrar instância órfã antes de iniciar | `fix/CHG-001.diff` |
| CHG-002 | code | `app/desktop.py` | Garantir parada de `runtime_mgr` e Uvicorn no bloco `finally` | `fix/CHG-002.diff` |

- **Testes de reprodução e regressão:** `tests_py/test_runtime_manager.py::test_start_postgres_stops_orphaned_instance_before_start` (`36 passed` na suíte completa).

## Agent Notes

- Severidade `medium` e prioridade `P2` assumidas pela rota expressa.
- `feature: unclassified` (termo sugerido para `taxonomy.yaml`: `gerenciamento-runtime-local`).
