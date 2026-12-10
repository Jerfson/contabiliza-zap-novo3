---
schema_version: 1
id: BUG-20261203-KL09
display_number: 9
title: Gerador de licença falha quando secrets/private_license_key.pem não existe e keygen não cria a pasta secrets
status: resolved
phase: resolved
severity: medium
priority: P1
created: 2026-12-03
updated: 2026-12-03
express: true

origin:
  type: manual-report
  external_ref: null

area: empacotamento-desktop
module: packaging
feature: licenciamento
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
    - _reversa_sdd/addenda/bug-BUG-20261203-KL09-v001.md#comportamento-esperado
  affected_code:
    - scripts/gerar_licenca.ps1
    - app/packaging/generate_license.py
  root_cause:
    state: confirmed
    hypothesis: "1) app/packaging/generate_license.py:cmd_keygen escreve em out_path sem criar o diretório pai (secrets/), falhando com FileNotFoundError em instalações limpas; 2) scripts/gerar_licenca.ps1 apenas aborta em vez de oferecer gerar o par de chaves interativamente quando secrets/private_license_key.pem não existe."
    causal_path:
      - "scripts/gerar_licenca.ps1:17-22 verifica Test-Path secrets\\private_license_key.pem e sai com exit 1"
      - "A mensagem orienta rodar 'python -m app.packaging.generate_license keygen'"
      - "app/packaging/generate_license.py:28 executa out_path.write_bytes(priv_pem) sem out_path.parent.mkdir(parents=True, exist_ok=True)"
    evidence:
      - ref: evidence/reproduction.md
        observation: "Pasta secrets/ inexistente no workspace; cmd_keygen não possui mkdir(parents=True, exist_ok=True)."
    code_refs:
      - file: app/packaging/generate_license.py
        symbol: cmd_keygen
        commit: null
      - file: scripts/gerar_licenca.ps1
        symbol: "$KeyPath"
        commit: null
  reproduction_tests:
    - tests_py/test_packaging.py::test_cmd_keygen_creates_parent_directory
  regression_tests:
    - tests_py/test_packaging.py::test_cmd_keygen_creates_parent_directory
    - tests_py/test_packaging.py::test_gerar_licenca_ps1_offers_keygen_when_missing

spec_verdict: spec-gap
change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_packaging.py
    purpose: Testes de reprodução e regressão para criação de secrets/ e oferta de keygen
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: code
    artifact: app/packaging/generate_license.py
    purpose: Criar diretório pai em cmd_keygen antes de gravar a chave
    diff: fix/CHG-002.diff
  - id: CHG-003
    kind: code
    artifact: scripts/gerar_licenca.ps1
    purpose: Oferecer geração interativa de par de chaves quando secrets/private_license_key.pem faltar
    diff: fix/CHG-003.diff
  - id: CHG-004
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261203-KL09-v001.md
    purpose: Adendo aditivo especificando comportamento de keygen e fallback no gerador (spec-gap)
    diff: null
change_risk:
  classification: baixa
  reasons:
    - "Criação automática do diretório pai em cmd_keygen e opção interativa em gerar_licenca.ps1"
    - "Sem alteração automática de DEFAULT_PUBLIC_KEY_B64 nem sobrescrita de chave existente"

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Gerador de licença falha quando secrets/private_license_key.pem não existe e keygen não cria a pasta secrets

## Summary

Ao executar `scripts/gerar_licenca.bat` em um clone novo onde `secrets/private_license_key.pem` ainda não existe, o script aborta orientando rodar `keygen`, mas `cmd_keygen` em `app/packaging/generate_license.py` não cria a pasta `secrets/` antes de gravar o `.pem`.

## Expected Behavior

`cmd_keygen` deve criar o diretório pai (`out_path.parent.mkdir(parents=True, exist_ok=True)`) antes de salvar a chave privada, e `scripts/gerar_licenca.ps1` deve oferecer gerar o par de chaves quando `secrets\private_license_key.pem` não existir (alertando para atualizar `DEFAULT_PUBLIC_KEY_B64` caso gere uma chave nova).

## Actual Behavior

`scripts/gerar_licenca.ps1` aborta com erro e `cmd_keygen` falha com `FileNotFoundError` se a pasta `secrets/` não existir.

## Steps to Reproduce

1. Remover ou não ter a pasta `secrets/` no projeto.
2. Executar `scripts\gerar_licenca.bat` (ou `python -m app.packaging.generate_license keygen`).

## Evidence

- `evidence/reproduction.md`

## Suspected Area

- `app/packaging/generate_license.py`
- `scripts/gerar_licenca.ps1`

## Acceptance Criteria

- `cmd_keygen` cria `out_path.parent` automaticamente quando ele não existe.
- `scripts/gerar_licenca.ps1` oferece gerar o par de chaves quando `secrets\private_license_key.pem` está ausente, sem sobrescrever chaves existentes e avisando sobre `DEFAULT_PUBLIC_KEY_B64`.

## Traceability

- **Specs**: `spec-gap`
- **Affected Code**: `scripts/gerar_licenca.ps1`, `app/packaging/generate_license.py`
- **Root Cause**: confirmada em `app/packaging/generate_license.py:28` e `scripts/gerar_licenca.ps1:18-22`

## Resolution

- **Causa raiz (`confirmed`)**: `cmd_keygen` não criava o diretório `secrets/` antes de gravar `private_license_key.pem`, e `scripts/gerar_licenca.ps1` apenas abortava em vez de oferecer gerar a chave.
- **Veredito de spec**: `spec-gap` (adendo aditivo gerado em `_reversa_sdd/addenda/bug-BUG-20261203-KL09-v001.md`).
- **Resolution kind**: `fixed`

| ID | Tipo | Artefato | Propósito | Diff / Ref |
|---|---|---|---|---|
| CHG-001 | test | `tests_py/test_packaging.py` | Testes de reprodução e regressão | `fix/CHG-001.diff` |
| CHG-002 | code | `app/packaging/generate_license.py` | Criar diretório pai em `cmd_keygen` | `fix/CHG-002.diff` |
| CHG-003 | code | `scripts/gerar_licenca.ps1` | Oferecer `keygen` interativo quando chave faltar | `fix/CHG-003.diff` |
| CHG-004 | specification | `_reversa_sdd/addenda/bug-BUG-20261203-KL09-v001.md` | Especificar comportamento esperado | `_reversa_sdd/addenda/bug-BUG-20261203-KL09-v001.md` |

- **Prova vermelho para verde**:
  - Vermelho (antes de CHG-002/003): `python -m pytest tests_py/test_packaging.py -v` -> `1 failed, 5 passed` (`FileNotFoundError` em `cmd_keygen`).
  - Verde (após CHG-002/003): `python -m pytest tests_py/test_packaging.py -v` -> `6 passed in 0.12s`.

## Agent Notes

- Severidade (`medium`) e prioridade (`P1`) assumidas na rota expressa.
