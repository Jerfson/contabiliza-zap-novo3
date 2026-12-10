---
schema_version: 1
id: BUG-20261201-QR7K
display_number: 5
title: Evolution API local não gera QR Code porque Baileys usa versão desatualizada do WhatsApp Web
status: resolved
phase: resolved
severity: high
priority: P1
created: 2026-12-01
updated: 2026-12-01

origin:
  type: manual-report
  external_ref: null

area: provedores-whatsapp
module: runtime-local
feature: evolution-api-qrcode
labels: []

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "3/3"
  suspected_triggers:
    - "Subir Evolution API v2.2.3 sem CONFIG_SESSION_PHONE_VERSION definido"

blocking: []

relationships:
  - bug: BUG-20261130-EV40
    type: related-to
    state: proposed
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "Mesmo com DATABASE_SAVE_DATA_INSTANCE=true, a nova instância fica em close/connecting sem QR Code por versão antiga do WhatsApp Web."

traceability:
  specs:
    - "_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02"
    - "_reversa_sdd/addenda/bug-BUG-20261201-QR7K-v001.md#RF-RUNTIME-03"
  affected_code:
    - "app/services/runtime_manager.py"
    - "app/services/provider.py"
  root_cause:
    state: confirmed
    hypothesis: "O pacote baileys empacotado em runtime/evolution-api traz versão fixa desatualizada em baileys-version.json ([2, 3000, 1019707846]), enquanto o WhatsApp Web atual exige versão mais recente ([2, 3000, 1043857760]). Como LocalRuntimeManager.start() não define CONFIG_SESSION_PHONE_VERSION, o handshake WebSocket falha antes de emitir o evento qr e GET /instance/connect/{inst} retorna {\"count\": 0}."
    causal_path:
      - "runtime/evolution-api/node_modules/baileys/lib/Defaults/baileys-version.json define [2, 3000, 1019707846]"
      - "app/services/runtime_manager.py: LocalRuntimeManager.start() não define CONFIG_SESSION_PHONE_VERSION no env da Evolution API"
      - "WhatsApp Web rejeita o handshake e Baileys não emite QR Code (GET /instance/connect retorna {\"count\": 0})"
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "fetchLatestBaileysVersion() retorna [2, 3000, 1043857760], enquanto baileys-version.json tem [2, 3000, 1019707846]; POST /instance/create e GET /instance/connect retornam sem QR Code."
    code_refs:
      - file: "app/services/runtime_manager.py"
        symbol: "LocalRuntimeManager.start"
  reproduction_tests:
    - "tests_py/test_runtime_manager.py::test_runtime_manager_start_sets_config_session_phone_version"
  regression_tests:
    - "tests_py/test_runtime_manager.py::test_runtime_manager_start_sets_config_session_phone_version"

spec_verdict: spec-gap

change_risk:
  classification: baixa
  reasons:
    - "Alteração restrita à configuração de ambiente da Evolution API em runtime_manager.py"
    - "Sem impacto em banco SQLite, contratos HTTP internos ou dados de clientes"

change_set:
  - id: CHG-001
    kind: code
    artifact: app/services/runtime_manager.py
    purpose: "Resolver e injetar CONFIG_SESSION_PHONE_VERSION no ambiente da Evolution API"
    diff: fix/CHG-001.diff
  - id: CHG-002
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261201-QR7K-v001.md
    purpose: "Especificar injeção de CONFIG_SESSION_PHONE_VERSION para compatibilidade Baileys/WhatsApp Web"
    diff: null

closure:
  policy: local-software
  satisfied: true
resolution_kind: fixed
---

# Evolution API local não gera QR Code porque Baileys usa versão desatualizada do WhatsApp Web

## Summary

Ao criar ou reconectar uma instância WhatsApp Baileys na Evolution API v2.2.3 empacotada, o sistema não exibe o QR Code para pareamento porque a Evolution API retorna `{"count": 0}`.

## Expected Behavior

Conforme `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02`, ao iniciar a Evolution API v2 no runtime local e acionar `Conectar WhatsApp (QR Code)`, a instância deve conectar ao WhatsApp Web e retornar `qrcode.base64` para exibição na interface.

## Actual Behavior

Mesmo após deletar e recriar a instância `contabilizazap` (`POST /instance/create` com `qrcode: true`), `GET /instance/connect/contabilizazap` retorna `{"count": 0}` e `connectionStatus` permanece `close`, exibindo o aviso de reconexão sem QR Code na tela.

## Steps to Reproduce

1. Iniciar o sistema desktop com `LocalRuntimeManager.start()`.
2. Na aba Configurações, clicar em `Conectar WhatsApp (QR Code)` (ou `Desconectar` e depois `Conectar WhatsApp (QR Code)`).
3. Observar que `GET /instance/connect/contabilizazap` retorna `{"count": 0}` e nenhum QR Code é gerado.

## Evidence

- Prints: `evidence/evolution-reconexao-sem-qrcode.png`, `evidence/evolution-reconexao-sem-qrcode-2.png`
- Cápsula de reprodução: `evidence/reproduction.md`

## Suspected Area

- `app/services/runtime_manager.py` (`LocalRuntimeManager.start`)

## Acceptance Criteria

1. `LocalRuntimeManager.start()` resolve e injeta `CONFIG_SESSION_PHONE_VERSION` atualizado (com fallback seguro) no ambiente da Evolution API v2.
2. Testes automatizados validam a presença de `CONFIG_SESSION_PHONE_VERSION` no ambiente passado ao processo `node.exe`.

## Traceability

- Spec: `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02`
- Código afetado: `app/services/runtime_manager.py`

## Resolution

- **Causa raiz (`confirmed`):** O `baileys-version.json` empacotado em `runtime/evolution-api` continha versão desatualizada `[2, 3000, 1019707846]`, enquanto `LocalRuntimeManager.start()` não definia `CONFIG_SESSION_PHONE_VERSION` no ambiente da Evolution API, levando o WhatsApp Web a rejeitar o handshake antes da emissão do QR Code.
- **Veredito de spec aprovado:** `spec-gap` (adendo aditivo registrado em `_reversa_sdd/addenda/bug-BUG-20261201-QR7K-v001.md#RF-RUNTIME-03`).
- **Resolution kind:** `fixed`
- **Closure policy (`local-software`):** satisfeita (`38 passed` em `pytest -p no:cacheprovider -v`).

| Change | Tipo | Artefato | Propósito | Diff / Ref |
| :--- | :--- | :--- | :--- | :--- |
| CHG-001 | code | `app/services/runtime_manager.py` | Resolver e injetar `CONFIG_SESSION_PHONE_VERSION` no ambiente da Evolution API | `fix/CHG-001.diff` |
| CHG-002 | specification | `_reversa_sdd/addenda/bug-BUG-20261201-QR7K-v001.md` | Adendo aditivo especificando `CONFIG_SESSION_PHONE_VERSION` (`RF-RUNTIME-03`) | `_reversa_sdd/addenda/bug-BUG-20261201-QR7K-v001.md` |

- **Testes de reprodução e regressão:** `tests_py/test_runtime_manager.py::test_runtime_manager_start_sets_config_session_phone_version` (vermelho antes do `CHG-001`: `AssertionError: assert ''.startswith('2.3000.')`; verde após `CHG-001`: `38 passed` na suíte completa).

## Agent Notes

- Fluxo completo do Reversa solicitado pelo usuário em 2026-12-01.
