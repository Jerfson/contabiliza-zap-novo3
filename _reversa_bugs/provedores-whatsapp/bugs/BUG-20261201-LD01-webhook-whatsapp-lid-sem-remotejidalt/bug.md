---
schema_version: 1
id: BUG-20261201-LD01
display_number: 6
title: Webhook ignora comprovantes quando Evolution API v2.2.3 envia remoteJid @lid sem remoteJidAlt
status: resolved
phase: resolved
resolution_kind: fixed
closure_satisfied: true
severity: high
priority: P1
created: 2026-12-01
updated: 2026-12-01

origin:
  type: manual-report
  external_ref: null

area: provedores-whatsapp
module: runtime-local
feature: whatsapp-evolution
labels:
  - spec-gap

visibility: normal
security_suspected: false

reproduction:
  classification: deterministic
  rate: "3/3"
  suspected_triggers:
    - "Receber documento ou imagem de cliente cujo WhatsApp entrega key.remoteJid no formato @lid na Evolution API v2.2.3 sem key.remoteJidAlt"

blocking: []

relationships:
  - bug: BUG-20261201-QR7K
    type: related-to
    state: proposed
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "Mesmo runtime local Evolution API v2.2.3 + Baileys usando protocolo moderno do WhatsApp Web com identificadores @lid."

traceability:
  specs: []
  affected_code:
    - "app/services/webhook.py#process_evolution_webhook"
    - "app/services/webhook.py#_extract_sender_digits"
  root_cause:
    summary: "A Evolution API v2.2.3 entrega mensagens recebidas com key.remoteJid terminando em @lid e sem key.remoteJidAlt. O handler de webhook descarta @lid e não possui resolução de LID para número de telefone (nem consulta ao store/contatos da Evolution API nem persistência de LID do cliente)."
    state: confirmed
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "findMessages retorna key.remoteJid='64188454023354@lid' sem remoteJidAlt; client_receipts permanece vazio."
  regression_tests:
    - "tests_py/test_webhook_review.py::test_webhook_uses_remote_jid_alt_when_remote_jid_is_lid"
    - "tests_py/test_webhook_review.py::test_webhook_resolves_lid_without_remote_jid_alt_via_contacts"

agent_notes:
  - "Severidade high e prioridade P1 propostas na triagem inicial do /reversa-debugger; aguardando confirmação humana e execução do /reversa-debugger-fix."
  - "Spec gap: não há requisito em _reversa_sdd/ definindo mapeamento de WhatsApp LID (@lid) para clientes."
---

# BUG-20261201-LD01: Webhook ignora comprovantes quando Evolution API v2.2.3 envia remoteJid @lid sem remoteJidAlt

## Expected Behavior

Ao receber um documento ou imagem de um cliente ativo no WhatsApp, o webhook `/api/webhooks/evolution` deve identificar o cliente correspondente e marcar a competência atual como `in_review` para aprovação. (Comportamento de resolução para `@lid` sem `remoteJidAlt` não está especificado em `_reversa_sdd/`.)

## Observed Behavior

Mesmo com a Evolution API conectada (`state: open`) e o webhook apontando para `http://127.0.0.1:3000/api/webhooks/evolution`, os anexos recebidos não aparecem na fila de aprovação (`client_receipts` fica vazio).

## Evidence

- `intake/relato-20261201-1332.md`
- `evidence/reproduction.md`
