# Cápsula de Reprodução (BUG-20261201-QR7K)

- **Ambiente:** Windows 11, Python 3.11/3.12, Evolution API v2.2.3 empacotada em `runtime/evolution-api`
- **Comando executado:** `POST /instance/create` (`{"instanceName": "contabilizazap", "integration": "WHATSAPP-BAILEYS", "qrcode": true}`) seguido de `GET /instance/connect/contabilizazap`
- **Resultado observado:** `POST /instance/create` retornou HTTP 201 sem campo `qrcode`; `GET /instance/connect/contabilizazap` retornou HTTP 200 `{"count": 0}`; `fetchInstances` mostrou `connectionStatus: "close"`.
- **Verificação de versão Baileys:** `runtime/evolution-api/node_modules/baileys/lib/Defaults/baileys-version.json` contém `[2, 3000, 1019707846]`, enquanto `fetchLatestBaileysVersion()` no próprio Node retornou `[2, 3000, 1043857760]`.
- **Taxa:** determinístico (`3/3`)
