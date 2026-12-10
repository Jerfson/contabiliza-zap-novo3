# Cápsula de Reprodução

- **Bug:** `BUG-20261130-EV40`
- **Comando:** `POST http://127.0.0.1:8080/instance/create` com `{"instanceName": "contabilizazap", "integration": "WHATSAPP-BAILEYS", "qrcode": true}`
- **Resultado observado:** `HTTP 400`
- **Resposta:** `{"status":400,"error":"Bad Request","response":{"message":["TypeError: Cannot read properties of undefined (reading 'state')"]}}`
- **Causa no código da Evolution API (`whatsapp.baileys.service.ts:546-567`):** `defineAuthState()` retorna `undefined` quando `DATABASE_SAVE_DATA_INSTANCE !== 'true'`.
