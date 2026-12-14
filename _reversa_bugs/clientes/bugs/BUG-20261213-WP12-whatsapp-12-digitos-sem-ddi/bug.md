---
schema_version: 1
id: BUG-20261213-WP12
display_number: 11
title: normalize_whatsapp aceita numero brasileiro de 12 digitos sem DDI 55 e Evolution API exibe JSON bruto quando exists=False
status: resolved
phase: resolved
severity: medium
priority: P2
express: true
created: 2026-12-13
updated: 2026-12-13

origin:
  type: manual-report
  external_ref: null

area: clientes
module: db
feature: whatsapp-evolution
labels:
  - spec-correta
  - express-route

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "1/1"

blocking: []

relationships: []

traceability:
  specs:
    - "_reversa_sdd/sdd/client-management.md#ec-01-whatsapp-em-formato-variado"
    - "_reversa_sdd/sdd/client-management.md#ec-02-telefone-invalido"
  affected_code:
    - "app/services/clients.py"
    - "app/services/provider.py"
  root_cause:
    state: confirmed
    hypothesis: "normalize_whatsapp aceita qualquer quantidade entre 10 e 15 digitos sem validar DDI 55 para 12+ digitos, permitindo salvar numero invalido como 989984714199; alem disso, EvolutionWhatsappProvider.send serializa dict bruto quando exists=False."
    causal_path:
      - "app/services/clients.py:23-27 validava apenas len(digits) entre 10 e 15 e so adicionava 55 para 10 ou 11 digitos"
      - "Numero digitado com 12 digitos sem DDI 55 (ex: 989984714199) era salvo sem erro e sem DDI"
      - "app/services/provider.py:305 enviava 989984714199 para Evolution API, que retornava exists=False"
      - "app/services/provider.py:315-318 convertia o dict da Evolution API em string bruta no historico"
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "Cliente ID 50 salvo com whatsapp='989984714199' em data/balcao.sqlite e falhas 13, 14, 16, 17 em dispatch_logs"
    code_refs:
      - file: "app/services/clients.py"
        symbol: "normalize_whatsapp"
      - file: "app/services/provider.py"
        symbol: "EvolutionWhatsappProvider.send"
  reproduction_tests:
    - "tests_py/test_core.py::test_normalize_whatsapp_and_render_template"
    - "tests_py/test_providers.py::test_evolution_provider_formats_nonexistent_whatsapp_error"
  regression_tests:
    - "tests_py/test_core.py"
    - "tests_py/test_providers.py"

spec_verdict: spec-correta
resolution_kind: fixed
closure:
  policy: local-software
  satisfied: true
  closed_at: 2026-12-13

change_risk:
  classification: baixa
  reasons:
    - "Alteracao cirurgica e reversivel em normalize_whatsapp e na formatacao de erro do EvolutionWhatsappProvider.send"
    - "Preserva compatibilidade com todos os formatos validos (10/11 digitos sem DDI e 12/13 digitos com DDI 55)"

change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_core.py
    purpose: Testes de rejeicao de 12 digitos sem DDI 55, 14 digitos com DDI 55 e remocao de 0 inicial
  - id: CHG-002
    kind: test
    artifact: tests_py/test_providers.py
    purpose: Teste de formatacao legivel quando Evolution API retorna exists=False
  - id: CHG-003
    kind: code
    artifact: app/services/clients.py
    purpose: Validacao brasileira de DDI 55 e remocao de 0 inicial em normalize_whatsapp
  - id: CHG-004
    kind: code
    artifact: app/services/provider.py
    purpose: Helper _format_evolution_error_item para erros exists=False da Evolution API
---

# BUG-20261213-WP12: normalize_whatsapp aceita numero brasileiro de 12 digitos sem DDI 55

## Expected Behavior

Conforme `_reversa_sdd/sdd/client-management.md` (EC-01 e EC-02), números brasileiros válidos devem ser normalizados para `55 + DDD + número` (12 ou 13 dígitos), e números com quantidade incompatível de dígitos (como 12 dígitos sem DDI `55`, ou `55` com 14+ dígitos) devem ser rejeitados no cadastro com mensagem clara. Na falha de envio da Evolution API com `exists: False`, o erro exibido no histórico deve ser legível.

## Observed Behavior

O cliente ID 50 (`A C MENDES JUNIOR LTDA`) foi salvo com `whatsapp = '989984714199'` (12 dígitos sem `55`). Ao disparar regra ou mensagem avulsa pela Evolution API, o envio falhou com `{'jid': '989984714199@s.whatsapp.net', 'exists': False, 'number': '989984714199'}`.

## Resolution

- **Causa raiz (confirmada):** `normalize_whatsapp` aceitava números de 10 a 15 dígitos sem validar DDI `55` acima de 11 dígitos, permitindo salvar `989984714199`; além disso, `EvolutionWhatsappProvider.send` serializava o dicionário bruto de erro quando `exists: False`.
- **Veredito de spec aprovado:** `spec-correta` (`_reversa_sdd/sdd/client-management.md` já especificava a normalização para DDI `55` e rejeição de telefones inválidos).
- **resolution_kind:** `fixed` (`closure_policy: local-software` satisfeita).
- **Prova vermelho -> verde:**
  - Vermelho: `pytest tests_py/test_core.py tests_py/test_providers.py` -> `2 failed, 4 passed`.
  - Verde: `pytest tests_py/` -> `42 passed, 1 warning in 8.65s`.

| Change | Tipo | Artefato | Diff |
| :--- | :--- | :--- | :--- |
| CHG-001 | test | `tests_py/test_core.py` | [CHG-001.diff](fix/CHG-001.diff) |
| CHG-002 | test | `tests_py/test_providers.py` | [CHG-002.diff](fix/CHG-002.diff) |
| CHG-003 | code | `app/services/clients.py` | [CHG-003.diff](fix/CHG-003.diff) |
| CHG-004 | code | `app/services/provider.py` | [CHG-004.diff](fix/CHG-004.diff) |

## Agent Notes

- Severidade `medium` e prioridade `P2` assumidas na rota expressa.
- O registro do cliente ID 50 no banco local permanece com `989984714199` até o usuário informar o número correto para atualização (ou editar pela interface).
