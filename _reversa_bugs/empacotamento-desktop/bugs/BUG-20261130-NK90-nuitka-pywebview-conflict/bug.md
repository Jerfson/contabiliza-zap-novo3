---
schema_version: 1
id: BUG-20261130-NK90
display_number: 3
title: Build Nuitka falha por conflito de --include-package=webview com o plugin pywebview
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

area: empacotamento-desktop
module: packaging
feature: build-nuitka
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
    - "_reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md#RF-PACK-01"
  affected_code:
    - app/packaging/build_desktop.ps1
  root_cause:
    state: confirmed
    hypothesis: "build_desktop.ps1 passava --include-package=webview, forçando inclusão de webview.platforms.android em conflito com o plugin interno pywebview do Nuitka, além de não abortar quando $LASTEXITCODE != 0."
    causal_path:
      - "build_desktop.ps1 executava python -m nuitka com --include-package=webview"
      - "O plugin pywebview do Nuitka exclui webview.platforms.android no Windows, causando FATAL conflict"
      - "Sem verificação de $LASTEXITCODE, o script prosseguia copiando public/ e runtime/ sem desktop.exe"
    evidence:
      - ref: evidence/reproduction.md
        observation: "Nuitka 4.4 abortou com FATAL: pywebview: Conflict between user and plugin decision for module 'webview.platforms.android'."
      - ref: fix/CHG-002.diff
        observation: "Após remover --include-package=webview, Nuitka gerou dist/desktop.dist/desktop.exe e Inno Setup gerou dist/ContabilizaZap_Setup.exe (201,85 MB)."
    code_refs:
      - file: app/packaging/build_desktop.ps1
        symbol: nuitka-invocation
  reproduction_tests:
    - "tests_py/test_packaging.py::test_build_desktop_script_avoids_webview_plugin_conflict_and_checks_exit_code"
  regression_tests:
    - "tests_py/test_packaging.py::test_build_desktop_script_avoids_webview_plugin_conflict_and_checks_exit_code"

spec_verdict: spec-gap

change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_packaging.py
    purpose: "Garante ausência de --include-package=webview e validação de $LASTEXITCODE em build_desktop.ps1"
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: app/packaging/build_desktop.ps1
    purpose: "Remove --include-package=webview, adiciona --assume-yes-for-downloads e checa $LASTEXITCODE"
    diff: fix/CHG-002.diff
  - id: CHG-003
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md
    purpose: "Adendo aditivo RF-PACK-01 especificando flags de build Nuitka"
    diff: null

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Build Nuitka falha por conflito de --include-package=webview com o plugin pywebview

## Summary
A execução de `app/packaging/build_desktop.ps1` falhava na etapa do Nuitka devido à flag `--include-package=webview` em conflito com o plugin interno `pywebview` do Nuitka, e não interrompia o script quando `python -m nuitka` retornava erro.

## Expected Behavior
Conforme especificado no adendo `_reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md#RF-PACK-01`, `build_desktop.ps1` deve compilar `app/desktop.py` com Nuitka sem `--include-package=webview` e interromper imediatamente se `$LASTEXITCODE -ne 0`.

## Actual Behavior
Nuitka abortava com `FATAL: pywebview: Conflict between user and plugin decision for module 'webview.platforms.android'.` e o script continuava copiando `public/` e `runtime/`.

## Steps to Reproduce
1. Executar `powershell -ExecutionPolicy Bypass -File .\app\packaging\build_desktop.ps1`.
2. Observar o erro fatal do Nuitka 4.4 antes da geração de `dist/desktop.dist/desktop.exe`.

## Evidence
- `evidence/reproduction.md`

## Suspected Area
`app/packaging/build_desktop.ps1`

## Acceptance Criteria
- `build_desktop.ps1` não passa `--include-package=webview` e valida `$LASTEXITCODE`.
- Build do Nuitka gera `dist/desktop.dist/desktop.exe` e Inno Setup gera `dist/ContabilizaZap_Setup.exe`.

## Traceability
- **Specs:** `_reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md#RF-PACK-01`
- **Affected code:** `app/packaging/build_desktop.ps1`
- **Root cause:** Flag `--include-package=webview` conflitante e ausência de check de `$LASTEXITCODE` (`confirmed`).

## Resolution
- **Root cause:** `confirmed` (flag `--include-package=webview` em conflito com o plugin `pywebview` do Nuitka).
- **Veredito de spec:** `spec-gap` (aprovado por `jerf-dev`, adendo gerado em `_reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md`).
- **Resolution kind:** `fixed` (`closure.policy: local-software`, `closure.satisfied: true`).

### Change Set
| ID | Tipo | Artefato | Propósito | Diff |
|---|---|---|---|---|
| CHG-001 | test | `tests_py/test_packaging.py` | Valida flags e check de `$LASTEXITCODE` no script de build | `fix/CHG-001.diff` |
| CHG-002 | code | `app/packaging/build_desktop.ps1` | Remove `--include-package=webview` e checa `$LASTEXITCODE` | `fix/CHG-002.diff` |
| CHG-003 | specification | `_reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md` | Adendo aditivo `RF-PACK-01` | N/A (novo arquivo) |

### Prova dos testes (vermelho -> verde)
- **Vermelho (antes da correção):** `python -m pytest tests_py/test_packaging.py -q` -> `F [100%]`
- **Verde (após a correção):** `python -m pytest tests_py -q` -> `33 passed [100%]`
- **Validação real:** `build_desktop.ps1` gerou `dist/desktop.dist/desktop.exe` e `ISCC.exe` gerou `dist/ContabilizaZap_Setup.exe` (`201,85 MB`).

## Agent Notes
- Severidade `high` e prioridade `P1` assumidas na rota expressa.
- `change_risk`: baixa (alteração pontual no script de build).
