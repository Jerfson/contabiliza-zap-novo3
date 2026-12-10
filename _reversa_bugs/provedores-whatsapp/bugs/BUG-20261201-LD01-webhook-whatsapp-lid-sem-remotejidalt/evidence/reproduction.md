# Evidência de Reprodução - BUG-20261201-LD01

## Passos observados

1. Conectar instância `contabilizazap` na Evolution API v2.2.3 local (`http://127.0.0.1:50120`).
2. Cadastrar cliente ativo em `balcao.sqlite` com número `5598991557039`.
3. Enviar anexo (`documentMessage`) a partir do WhatsApp desse cliente.
4. Consultar `POST /chat/findMessages/contabilizazap`:
   - `{"key": {"id": "3EB0558D5FD820701E121C", "fromMe": false, "remoteJid": "64188454023354@lid"}, "messageType": "documentMessage"}`
5. Consultar `POST /chat/findContacts/contabilizazap`:
   - Existe um contato com `remoteJid: "64188454023354@lid"` (`pushName: "jerfson"`) e outro contato separado com `remoteJid: "559891557039@s.whatsapp.net"` (`pushName: "jerfson"`).

## Resultado observado

`app/services/webhook.py` descarta `@lid` e tenta fallback em `key.remoteJidAlt`, que não existe na Evolution API v2.2.3 para esse payload. Resultado: `whatsapp` fica vazio, o webhook ignora o anexo e `client_receipts` permanece `[]`.
