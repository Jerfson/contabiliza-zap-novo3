# Investigation: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`

## 1. Formato de payload da Evolution API v2 (`messages.upsert`)

- Evento típico enviado pela Evolution API v2:
  ```json
  {
    "event": "messages.upsert",
    "instance": "contabil",
    "data": {
      "key": { "remoteJid": "5511999990001@s.whatsapp.net", "fromMe": false, "id": "..." },
      "pushName": "Ana",
      "message": {
        "documentMessage": { "fileName": "extrato-nov.pdf", "mimetype": "application/pdf" }
      }
    }
  }
  ```
- Variações suportadas de forma segura:
  - `event`: `"messages.upsert"` ou `"MESSAGES_UPSERT"`.
  - `data`: objeto único ou lista de objetos.
  - Chaves de anexo em `data.message`: `documentMessage`, `imageMessage`, `documentWithCaptionMessage`.
  - Extração do número: `remoteJid` (ignorando sufixos `@g.us` de grupo e removendo `@s.whatsapp.net` / `@c.us`).

## 2. Integração com módulos existentes

- `normalize_whatsapp` em `app/services/clients.py` normaliza números para `55 + DDD + número`.
- `dispatch_single_message` em `app/services/dispatcher.py` já envia pelo provedor ativo e grava em `dispatch_logs`, sendo ideal para disparar o aviso de **Rejeitar e avisar**.
- `app/services/settings.py` já possui `mask_secret` e preservação de segredos em branco no `PUT /api/settings`.
