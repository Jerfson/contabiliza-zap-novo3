# Adendo: Disparo Automático de Alertas de Certificado A1

- **Identificador da feature:** `009-auto-alertas-certificado-a1`
- **Data:** `2026-11-23`
- **Cenário:** `greenfield`

## Vigência

Vigente desde 2026-11-23.

## Resumo da entrega

Automação periódica e acionamento manual de alertas de renovação de Certificado Digital A1 por marcos configuráveis em dias (padrão `30, 15, 7, 0`) e alerta único para certificados vencidos (`expired`), com idempotência persistida em `cert_alert_dispatches` por `(client_id, cert_valid_until, milestone)` e envio simultâneo WhatsApp + SMTP. Entrega concluída com **7 de 7 ações** finalizadas em `actions.md` e `progress.jsonl`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/prd.md` | `4. Escopo (in)` | `componente-novo` | Alertas de Certificado A1 passam a contar com disparo automático recorrente por marcos configuráveis e sem duplicidade. |
| `_reversa_sdd/sdd/reminder-dispatcher.md` | `6.1 Requisitos Principais` | `componente-novo` | Agendador horário e `POST /api/dispatch/run-cert-alerts` executam `processCertificateAlerts` com idempotência em `cert_alert_dispatches` e configuração em `app_settings`. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/009-auto-alertas-certificado-a1/regression-watch.md`.

## Fontes

- `_reversa_forward/009-auto-alertas-certificado-a1/legacy-impact.md`
- `_reversa_forward/009-auto-alertas-certificado-a1/regression-watch.md`
- `_reversa_forward/009-auto-alertas-certificado-a1/requirements.md`
- `_reversa_forward/009-auto-alertas-certificado-a1/progress.jsonl`
- `_reversa_sdd/prd.md`
- `_reversa_sdd/sdd/reminder-dispatcher.md`
