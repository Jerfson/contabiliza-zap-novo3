# Cápsula de Reprodução

- **Bug:** `BUG-20261130-EV50`
- **Ambiente:** Windows, Python 3.12, `runtime/` com Node.js v20.18.1, PostgreSQL 16.6 portátil, Evolution API v2.2.3
- **Comando de verificação:** `GET http://127.0.0.1:8080/instance/fetchInstances` (header `apikey`)
- **Resultado observado:** HTTP 500
- **Resposta:**
  `{"status":500,"error":"Internal Server Error","response":{"message":"\nInvalid prisma.instance.findMany() invocation:\n\n\nThe table (not available) does not exist in the current database."}}`
- **Classificação:** `deterministic` (`1/1`)
