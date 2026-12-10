# Adendo: Canal de Envio por E-mail (SMTP)

- **Identificador da feature:** `008-canal-email-smtp`
- **Data:** `2026-11-23`
- **Cenário:** `greenfield`

## Vigência

Vigente desde 2026-11-23.

## Resumo da entrega

Adição do canal de envio por E-mail (`email_smtp`) usando módulos nativos (`node:net`/`node:tls`), configuração mascarada e teste de conexão na aba Configurações, e envio simultâneo automático (WhatsApp + E-mail) em regras recorrentes, avisos avulsos e alertas de Certificado A1 com registro independente no histórico. Entrega concluída com **7 de 7 ações** finalizadas em `actions.md` e `progress.jsonl`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/prd.md` | `7. Dependências externas` | `componente-novo` | Passa a contar com canal nativo de E-mail (SMTP) configurado em `app_settings` com envio simultâneo automático junto ao WhatsApp quando habilitado. |
| `_reversa_sdd/sdd/reminder-dispatcher.md` | `6.1 Requisitos Principais` | `componente-novo` | `processRulesForDate`, `sendAdHoc` e `sendCertificateRenewalReminder` disparam também no canal `email_smtp` quando `smtp_enabled = true`, registrando `falhou` ("Cliente sem e-mail cadastrado.") quando o cliente não tiver e-mail. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/008-canal-email-smtp/regression-watch.md`.

## Fontes

- `_reversa_forward/008-canal-email-smtp/legacy-impact.md`
- `_reversa_forward/008-canal-email-smtp/regression-watch.md`
- `_reversa_forward/008-canal-email-smtp/requirements.md`
- `_reversa_forward/008-canal-email-smtp/progress.jsonl`
- `_reversa_sdd/prd.md`
- `_reversa_sdd/sdd/reminder-dispatcher.md`
