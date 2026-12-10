---
schemaVersion: 1
generatedAt: "2026-11-27T10:14:30-03:00"
reversa:
  version: "1.3.6"
  kind: parity_specs
  producedBy: inspector
---

# Parity Specs

> Critérios de equivalência comportamental entre o sistema legado (Node.js) e o sistema alvo (Python + FastAPI).

## Estratégia de Validação Aplicada
- [x] **Characterization tests** (suíte `pytest` derivada do comportamento legado em `_reversa_sdd/`)
- [x] **Contract tests** (contratos HTTP `/api/*` e payloads JSON consumidos por `public/app.js`)
- [x] **Data parity** (compatibilidade de schema e leitura de `data/balcao.sqlite` existente)
- [ ] **Visual parity** — *Ignorado (`Screen Translator` em modo `skipped`, pois `public/` é preservado intacto).*

## Critérios de Paridade Aceita
- **Métrica primária:** 100% de aprovação na suíte de testes de paridade (`pytest`) + 0 regressões nos contratos `/api/*` usados por `public/app.js`.
- **Janela de observação:** Smoke test imediato pós-cutover + primeiro ciclo horário do agendador.
- **Critério de bloqueio de cutover:** Qualquer falha em login com hash `scrypt` legado, erro 500 em `/api/*` ou quebra de idempotência.

## Cobertura Adaptada ao Paradigma (`procedural → híbrido FastAPI + Pydantic + DI`)
- **Equivalência funcional padrão:** Mesmas entradas e status codes (`200`, `201`, `400`, `401`, `404`, `409`, `429`).
- **Validação na borda (Pydantic):** Erros de validação em schemas devem retornar HTTP `400` (ou tratado via handler) com `{ "error": "..." }` compatível com `public/app.js`.
- **Injeção de dependências (`Depends`):** `get_provider` e `get_email_provider` devem ser injetáveis para testes offline sem rede.
- **Idempotência:** Reexecuções de `process_rules_for_date` e `process_certificate_alerts` não podem duplicar envios já concluídos.

## Fluxos Críticos Cobertos
1. `parity_tests/01-auth.feature` — Setup, login `scrypt`, rate limit `429`, sessão e troca de senha.
2. `parity_tests/02-clients-csv-cert.feature` — CRUD de clientes, normalização WhatsApp, importação CSV transacional e parsing PKCS#12 A1.
3. `parity_tests/03-rules-dispatch-idempotency.feature` — Regras mensais, idempotência por competência, envio avulso, alertas A1 e dashboard/logs.
4. `parity_tests/04-providers-settings.feature` — Evolution API v2, SMTP, mascaramento e preservação de segredos.
