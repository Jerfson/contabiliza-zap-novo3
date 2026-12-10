# Investigation: Integração Evolution API

- Node.js v24.18.0 inclui `fetch` e `AbortSignal.timeout` nativos.
- Na Evolution API v2:
  - Envio de texto: `POST {baseUrl}/message/sendText/{instance}` com header `apikey: {apiKey}` e body `{ number, text }`.
  - Status da instância: `GET {baseUrl}/instance/connectionState/{instance}` com header `apikey: {apiKey}` (retorna `{ instance: { state: "open" | ... } }`).
- Em `src/server.js`, `createAppServer` hoje passa uma instância fixa de `LocalWhatsappProvider` para `processRulesForDate`, `sendAdHoc` e `sendCertificateRenewalReminder`. Passando `() => resolveActiveProvider(db)` (ou resolvendo por requisição quando `provider` não for explicitamente injetado nos testes), a troca entre `local` e `evolution` funciona imediatamente sem reiniciar o servidor.
