# Interface: Alertas e Lembretes de Certificado A1

## `GET /api/dashboard?days=30`
- **Query param**: `days` (`15`, `30` ou `60`; padrão `30`).
- **Response `200 JSON`**: mantém campos atuais e adiciona:
  ```json
  {
    "certAlertDays": 30,
    "certAlertsCount": 2,
    "certAlerts": [
      {
        "id": 1,
        "name": "PADARIA CENTRAL LTDA",
        "company": "PADARIA CENTRAL LTDA",
        "document": "12.345.678/0001-99",
        "whatsapp": "5511999998888",
        "cert_valid_until": "2026-11-20",
        "daysRemaining": -3,
        "urgency": "vencido"
      }
    ]
  }
  ```

## `POST /api/dispatch/cert-renewal`
- **Request JSON**: `{ "client_ids": [1], "days": 30 }` (se `client_ids` omitido, envia para todos os clientes em alerta na janela `days`).
- **Response `200 JSON`**: `{ "sent": 1, "failed": 0, "total": 1, "logs": [...] }`.
