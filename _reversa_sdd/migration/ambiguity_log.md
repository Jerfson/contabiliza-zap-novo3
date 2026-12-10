---
schemaVersion: 1
generatedAt: "2026-11-27T10:08:00-03:00"
reversa:
  version: "1.3.6"
  kind: ambiguity_log
  producedBy: curator
---

# Ambiguity Log

> Consolidação de itens pendentes, resolvidos com decisão humana e referidos à codificação.

## PENDENTES
_(Nenhum item pendente.)_

## RESOLVIDOS COM DECISÃO HUMANA
- **Paradigma alvo (`paradigm_decision.md`):** Escolhida **Opção 3 — Híbrido (`balanced`)** com FastAPI `APIRouter` + `Depends()` + Pydantic v2 na borda e serviços enxutos sobre SQLite.
- **`BR-HUMANA-001` (Retry automático):** Opção A — manter apenas registro `status = 'falhou'` na v1 para paridade 1:1; *retry* ficará para workers/agentes futuros.
- **`BR-HUMANA-002` (Rate limit e agendador em memória):** Opção A — manter em memória (single-worker `uvicorn`) na v1.
- **`BR-HUMANA-003` (Segredos em `app_settings`):** Opção A — manter compatível com `data/balcao.sqlite` atual durante a transição paralela.
- **Screen Translator (`screen_modernization_decision.md`):** `status: skipped` — frontend `public/` preservado intacto e servido estaticamente pelo FastAPI.

## REFERIDOS À CODIFICAÇÃO
_(Nenhum até o momento.)_
