---
schema_version: 1
id: BUG-20261203-DG7K
display_number: 7
title: Instalador seleciona python.exe bloqueado pelo Device Guard ou de venv de terceiros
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
relationships: []

traceability:
  specs:
    - _reversa_sdd/addenda/bug-BUG-20261203-DG7K-v001.md#deteccao-de-python-no-instalador
  affected_code:
    - scripts/instalar.bat
  root_cause:
    state: confirmed
    hypothesis: "O bloco de detecção de Python em scripts/instalar.bat aceita o primeiro retorno de 'where python' que não contenha 'WindowsApps', sem filtrar executáveis de ambientes virtuais (\\venv\\, \\.venv\\) e sem testar se o binário realmente executa e possui o módulo venv."
    causal_path:
      - "scripts/instalar.bat:16-21 executa 'where python' e seleciona o primeiro caminho sem 'WindowsApps'"
      - "No ambiente do usuário, C:\\Users\\jerfs\\AppData\\Local\\hermes\\hermes-agent\\venv\\Scripts\\python.exe precede os Pythons oficiais no PATH"
      - "O script não testa a execução do binário nem ignora venvs de terceiros, gravando esse caminho em PYTHON_EXE"
      - "Na linha 54, '%PYTHON_EXE%' -m venv '%ROOT%\\.venv' falha porque o binário é bloqueado pela política do Device Guard (Acesso negado)"
    evidence:
      - ref: evidence/reproduction.md
        observation: "where.exe python lista hermes-agent\\venv\\Scripts\\python.exe antes de Python312 e Python313; executar hermes-agent python.exe retorna UnauthorizedAccessException (Acesso negado), enquanto Python312\\python.exe --version retorna Python 3.12.10."
    code_refs:
      - file: scripts/instalar.bat
        symbol: "REM 1. Localiza Python oficial ou instala automaticamente"
        commit: null
  reproduction_tests:
    - tests_py/test_packaging.py::test_instalar_bat_ignores_third_party_venvs_and_validates_python_execution
  regression_tests:
    - tests_py/test_packaging.py::test_instalar_bat_ignores_third_party_venvs_and_validates_python_execution
    - tests_py/test_packaging.py::test_instalar_bat_checks_official_python_fallback_paths

spec_verdict: spec-gap
change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_packaging.py
    purpose: Testes de reprodução e regressão para detecção de Python no instalador
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: scripts/instalar.bat
    purpose: Filtrar venvs de terceiros e validar execução de candidatos Python com -c "import sys, venv"
    diff: fix/CHG-002.diff
  - id: CHG-003
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261203-DG7K-v001.md
    purpose: Adendo aditivo especificando detecção de Python no instalador (spec-gap)
    diff: null
change_risk:
  classification: baixa
  reasons:
    - "Alteração localizada apenas na detecção de Python em scripts/instalar.bat"
    - "Sem impacto em dados, banco ou contratos externos"
    - "Totalmente reversível"

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Instalador seleciona python.exe bloqueado pelo Device Guard ou de venv de terceiros

## Summary

Ao executar `scripts/instalar.bat`, o instalador detecta `C:\Users\jerfs\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe` como Python oficial e falha na etapa `[1/4] Criando ambiente virtual (.venv)...` porque esse executável é bloqueado pela política do Device Guard.

## Expected Behavior

Comportamento não especificado previamente em `_reversa_sdd/` (`spec-gap`). O instalador deve ignorar atalhos da Microsoft Store (`WindowsApps`), ambientes virtuais de terceiros (`\venv\`, `\.venv\`) e qualquer `python.exe` que falhe ao executar ou não possua o módulo `venv`, selecionando um Python oficial funcional (ou instalando o Python 3.11.9 oficial como fallback).

## Actual Behavior

`scripts/instalar.bat` aceita o primeiro resultado de `where python` que não contenha `WindowsApps` e tenta criar `.venv` com ele, abortando a instalação quando o executável está bloqueado pelo Device Guard.

## Steps to Reproduce

1. Ter um `python.exe` bloqueado pelo Device Guard ou pertencente a um `venv` de outra aplicação antes do Python oficial no `PATH`.
2. Executar `scripts\instalar.bat`.
3. Observar `Python detectado: ...\hermes-agent\venv\Scripts\python.exe` seguido de `[ERRO] Falha ao criar .venv.`

## Evidence

- `evidence/reproduction.md`

## Suspected Area

- `scripts/instalar.bat` (linhas 14 a 49)

## Acceptance Criteria

- `scripts/instalar.bat` ignora `WindowsApps`, `\venv\` e `\.venv\` ao inspecionar `where python`.
- Todo candidato a `PYTHON_EXE` (tanto de `where python` quanto dos caminhos padrão em `%LocalAppData%\Programs\Python\`) é validado executando `python.exe -c "import sys, venv"`.
- Se um candidato for bloqueado pelo Device Guard ou falhar na validação, o instalador continua buscando o próximo candidato funcional antes de recorrer ao download do Python 3.11.9.

## Traceability

- **Specs**: `spec-gap` (nenhuma spec existente cobre `scripts/instalar.bat`)
- **Affected Code**: `scripts/instalar.bat`
- **Root Cause**: confirmada em `scripts/instalar.bat:15-23`

## Resolution

- **Causa raiz (`confirmed`)**: `scripts/instalar.bat` aceitava o primeiro resultado de `where python` sem `WindowsApps`, permitindo selecionar `python.exe` de ambientes virtuais de terceiros ou bloqueado pelo Device Guard (`hermes-agent\venv\Scripts\python.exe`).
- **Veredito de spec**: `spec-gap` (aprovado pelo usuário; adendo aditivo gerado em `_reversa_sdd/addenda/bug-BUG-20261203-DG7K-v001.md`).
- **Resolution kind**: `fixed`

| ID | Tipo | Artefato | Propósito | Diff / Ref |
|---|---|---|---|---|
| CHG-001 | test | `tests_py/test_packaging.py` | Testes de reprodução e regressão | `fix/CHG-001.diff` |
| CHG-002 | code | `scripts/instalar.bat` | Filtrar `\venv\`/`\.venv\`/`WindowsApps` e validar com `-c "import sys, venv"` | `fix/CHG-002.diff` |
| CHG-003 | specification | `_reversa_sdd/addenda/bug-BUG-20261203-DG7K-v001.md` | Especificar detecção de Python do instalador | `_reversa_sdd/addenda/bug-BUG-20261203-DG7K-v001.md` |

- **Prova vermelho para verde**:
  - Vermelho (antes de CHG-002): `python -m pytest tests_py/test_packaging.py -v` -> `2 failed, 1 passed`.
  - Verde (após CHG-002): `python -m pytest tests_py/test_packaging.py -v` -> `3 passed in 0.04s`.
  - Verificação em `cmd.exe`: detecção ignorou `hermes-agent\venv\Scripts\python.exe` e selecionou `C:\Users\jerfs\AppData\Local\Programs\Python\Python312\python.exe`.

## Agent Notes

- Severidade (`high`) e prioridade (`P1`) assumidas na rota expressa.
- Proposta de taxonomia: adicionar `instalador-windows` em `features` de `taxonomy.yaml` (atualmente classificado como `unclassified` para não inventar termo fora do catálogo).
