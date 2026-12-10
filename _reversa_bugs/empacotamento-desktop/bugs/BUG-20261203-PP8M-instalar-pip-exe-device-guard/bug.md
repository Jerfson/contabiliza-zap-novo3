---
schema_version: 1
id: BUG-20261203-PP8M
display_number: 8
title: Instalador invoca .venv\Scripts\pip.exe bloqueado pelo Device Guard em vez de python.exe -m pip
status: resolved
phase: resolved
severity: high
priority: P1
created: 2026-12-03
updated: 2026-12-03
express: true

origin:
  type: manual-report
  external_ref: null

area: empacotamento-desktop
module: packaging
feature: unclassified
labels:
  - spec-gap

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "1/1"
  suspected_triggers: []

blocking: []
relationships:
  - bug: BUG-20261203-DG7K
    type: related-to
    state: proposed
    evidence: []

traceability:
  specs:
    - _reversa_sdd/addenda/bug-BUG-20261203-PP8M-v001.md#instalacao-de-dependencias-no-venv
  affected_code:
    - scripts/instalar.bat
  root_cause:
    state: confirmed
    hypothesis: "Na etapa [2/4], scripts/instalar.bat executa '%ROOT%\\.venv\\Scripts\\pip.exe' diretamente. O wrapper pip.exe gerado dentro de .venv\\Scripts\\ não é assinado e é bloqueado pelo Device Guard, enquanto '%ROOT%\\.venv\\Scripts\\python.exe -m pip' executa normalmente."
    causal_path:
      - "scripts/instalar.bat:71 chama '\"%ROOT%\\.venv\\Scripts\\pip.exe\" install -r \"%ROOT%\\requirements.txt\"'"
      - "Em ambientes com Device Guard / Controle de Aplicativo, o wrapper pip.exe sem assinatura dentro de .venv\\Scripts\\ é bloqueado (ApplicationFailedException)"
      - "O binário .venv\\Scripts\\python.exe executa normalmente (exit 0) e suporta -m pip"
    evidence:
      - ref: evidence/reproduction.md
        observation: ".venv\\Scripts\\python.exe --version retorna Python 3.12.10 (exit 0); .venv\\Scripts\\pip.exe --version falha com 'Uma política de Controle de Aplicativo bloqueou este arquivo'."
    code_refs:
      - file: scripts/instalar.bat
        symbol: "REM 3. Instala dependencias Python"
        commit: null
  reproduction_tests:
    - tests_py/test_packaging.py::test_instalar_bat_uses_python_module_pip_instead_of_pip_exe
  regression_tests:
    - tests_py/test_packaging.py::test_instalar_bat_uses_python_module_pip_instead_of_pip_exe

spec_verdict: spec-gap
change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_packaging.py
    purpose: Teste de reprodução e regressão para uso de python.exe -m pip
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: scripts/instalar.bat
    purpose: Substituir .venv\Scripts\pip.exe por .venv\Scripts\python.exe -m pip
    diff: fix/CHG-002.diff
  - id: CHG-003
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261203-PP8M-v001.md
    purpose: Adendo aditivo especificando instalação via python.exe -m pip (spec-gap)
    diff: null
change_risk:
  classification: baixa
  reasons:
    - "Substituição de chamada direta a pip.exe por python.exe -m pip em scripts/instalar.bat"
    - "Sem impacto em dados ou contratos externos"

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Instalador invoca .venv\Scripts\pip.exe bloqueado pelo Device Guard em vez de python.exe -m pip

## Summary

Na etapa `[2/4] Instalando dependencias Python...`, `scripts/instalar.bat` executa `".venv\Scripts\pip.exe" install -r requirements.txt`, que é bloqueado pelo Device Guard.

## Expected Behavior

O instalador deve instalar as dependências usando `".venv\Scripts\python.exe" -m pip install -r requirements.txt`, evitando executáveis wrappers sem assinatura em `.venv\Scripts\`.

## Actual Behavior

O instalador chama `.venv\Scripts\pip.exe` diretamente e falha com erro de política do Device Guard.

## Steps to Reproduce

1. Executar `scripts\instalar.bat` em ambiente Windows com política de Device Guard ativa.
2. Observar `[2/4] Instalando dependencias Python...` falhar ao invocar `.venv\Scripts\pip.exe`.

## Evidence

- `evidence/reproduction.md`

## Suspected Area

- `scripts/instalar.bat` (etapa `[2/4]`)

## Acceptance Criteria

- `scripts/instalar.bat` não invoca `pip.exe` diretamente; usa `"%ROOT%\.venv\Scripts\python.exe" -m pip install -r "%ROOT%\requirements.txt"`.

## Traceability

- **Specs**: `spec-gap`
- **Affected Code**: `scripts/instalar.bat`
- **Root Cause**: confirmada em `scripts/instalar.bat:71`

## Resolution

- **Causa raiz (`confirmed`)**: `scripts/instalar.bat` chamava `.venv\Scripts\pip.exe` diretamente na etapa `[2/4]`, o que é bloqueado pelo Device Guard por ser um wrapper sem assinatura digital, enquanto `.venv\Scripts\python.exe -m pip` executa normalmente.
- **Veredito de spec**: `spec-gap` (adendo aditivo gerado em `_reversa_sdd/addenda/bug-BUG-20261203-PP8M-v001.md`).
- **Resolution kind**: `fixed`

| ID | Tipo | Artefato | Propósito | Diff / Ref |
|---|---|---|---|---|
| CHG-001 | test | `tests_py/test_packaging.py` | Teste de reprodução e regressão | `fix/CHG-001.diff` |
| CHG-002 | code | `scripts/instalar.bat` | Usar `python.exe -m pip` em vez de `pip.exe` | `fix/CHG-002.diff` |
| CHG-003 | specification | `_reversa_sdd/addenda/bug-BUG-20261203-PP8M-v001.md` | Especificar instalação via `python.exe -m pip` | `_reversa_sdd/addenda/bug-BUG-20261203-PP8M-v001.md` |

- **Prova vermelho para verde**:
  - Vermelho (antes de CHG-002): `python -m pytest tests_py/test_packaging.py -v` -> `1 failed, 3 passed`.
  - Verde (após CHG-002): `python -m pytest tests_py/test_packaging.py -v` -> `4 passed in 0.07s`.

## Agent Notes

- Severidade (`high`) e prioridade (`P1`) assumidas na rota expressa.
