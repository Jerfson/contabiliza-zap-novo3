---
schemaVersion: 1
generatedAt: "2026-11-27T10:10:00-03:00"
reversa:
  version: "1.3.6"
  kind: risk_register
  producedBy: strategist
---

# Risk Register

| ID | Risco | Categoria | Prob. | Impacto | Mitigação | Contingência | Owner |
|---|---|---|---|---|---|---|---|
| `RSK-01` | Divergência no parsing de `.pfx`/`.p12` ICP-Brasil entre `node-forge` e `cryptography` | Técnico | Média | Alto | Testar com certificados reais e sintéticos (CN:CNPJ, SAN, cadeia CA) | Ajustar extração de OIDs em `certificate.py` antes do cutover | Dev (`jerf-dev`) |
| `RSK-02` | Incompatibilidade de hash `scrypt` existente em `auth_users` | Dados / Auth | Baixa | Alto | Replicar parâmetros exatos (`n=16384, r=8, p=1, dklen=64, salt=utf8`) do Node.js | Testar login em Python com hash gerado pelo Node.js | Dev (`jerf-dev`) |
| `RSK-03` | Concorrência de escrita no `balcao.sqlite` se Node e Python rodarem simultaneamente no mesmo arquivo | Dados | Média | Alto | Nunca rodar os dois servidores apontando para o mesmo `balcao.sqlite` ao mesmo tempo | Usar cópia de backup no teste paralelo | Operação (`jerf-dev`) |
| `RSK-04` | Regressão em contratos JSON esperados pelo frontend `public/app.js` | Paradigma / Contrato | Média | Médio | Validar status codes e nomes de campos camelCase/snake_case com testes de integração | Ajustar `alias` nos schemas Pydantic | Dev (`jerf-dev`) |
| `RSK-05` | Envio duplicado ao trocar de processo durante janela de disparo horário | Operacional | Baixa | Médio | Executar cutover fora do minuto de disparo ou confiar na idempotência de `dispatch_logs` e `cert_alert_dispatches` | Idempotência em banco já bloqueia duplicatas | Operação (`jerf-dev`) |
