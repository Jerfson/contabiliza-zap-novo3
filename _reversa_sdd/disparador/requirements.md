# Disparador

> Especificação funcional da unit `disparador` extraída de `src/services/dispatcher.js` e `src/server.js`.

## Visão Geral
Orquestra regras automáticas mensais de cobrança, envios avulsos, alertas de renovação de Certificado A1 (manuais e automáticos), consulta de histórico (`dispatch_logs`) e estatísticas do dashboard.

## Responsabilidades
- Criar, listar, alternar (`toggle`) e excluir regras automáticas (`reminder_rules`).
- Processar regras ativas do dia com idempotência por competência (`YYYY-MM`).
- Executar disparos avulsos (`ad-hoc`) por seleção de clientes e/ou tag.
- Identificar certificados A1 vencendo/vencidos (15/30/60 dias) e disparar alertas manuais ou automáticos por marcos.
- Consolidar métricas do dashboard e histórico filtrável de disparos.

## Regras de Negócio
- `day_of_month` da regra deve estar entre `1` e `28`. 🟢
- Idempotência de regras: se já existe log em `dispatch_logs` com `(rule_id, client_id, competence, status='enviado')`, o cliente é pulado (`skipped++`). 🟢
- Idempotência de alertas A1 automáticos: controlada por `(client_id, cert_valid_until, milestone)` em `cert_alert_dispatches`; marcos padrão `[30, 15, 7, 0]` e `'expired'` quando `daysRemaining < 0`. 🟢
- Urgência de certificado: `vencido` (`< 0`), `critico` (`<= 7`), `atencao` (`> 7`). 🟢
- Quando `emailProvider` está ativo, cada envio WhatsApp também aciona `sendSimultaneousEmail` e registra log próprio. 🟢
- Não há retry automático agendado para disparos com `status = 'falhou'`. 🔴

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Gerenciar regras automáticas | Must | `GET/POST /api/rules`, `PATCH /api/rules/:id/toggle`, `DELETE /api/rules/:id` |
| RF-02 | Executar regras do dia com idempotência | Must | `POST /api/dispatch/run-rules` retorna `{ dayOfMonth, competence, rulesMatched, sent, skipped, failed, logs }` |
| RF-03 | Enviar aviso avulso | Must | `POST /api/dispatch/adhoc` envia para `client_ids`/`tag` com template ou corpo livre |
| RF-04 | Alertas e renovação de Certificado A1 | Must | `POST /api/dispatch/cert-renewal` e `POST /api/dispatch/run-cert-alerts` |
| RF-05 | Dashboard e logs filtráveis | Must | `GET /api/dashboard?days=` e `GET /api/logs?clientId=&category=&status=&competence=&from=&to=&limit=` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Confiabilidade | Idempotência em banco para evitar envios duplicados | `src/db.js:67-68,94-100`, `src/services/dispatcher.js:140-162,582-615` | 🟢 |
| Disponibilidade | Agendador periódico a cada 1h no servidor | `src/server.js:353-362` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado uma regra ativa para o dia 10 e um cliente ativo com a tag da regra
Quando POST /api/dispatch/run-rules é chamado duas vezes na mesma competência
Então a primeira execução envia (sent=1, skipped=0) e a segunda pula (sent=0, skipped=1)
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02, RF-03, RF-04, RF-05 | Must | Núcleo operacional do sistema |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/dispatcher.js` | `listRules`, `createRule`, `toggleRule`, `deleteRule`, `processRulesForDate`, `sendAdHoc`, `listLogs`, `getExpiringCertificates`, `sendCertificateRenewalReminder`, `processCertificateAlerts`, `getDashboardStats` | 🟢 |
| `src/server.js` | Rotas `/api/rules*`, `/api/dispatch/*`, `/api/dashboard`, `/api/logs` e agendador | 🟢 |
