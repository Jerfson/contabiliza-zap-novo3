---
schemaVersion: 1
generatedAt: "2026-11-27T10:08:00-03:00"
reversa:
  version: "1.3.6"
  kind: discard_log
  producedBy: curator
---

# Discard Log

> Registro auditável de regras/mecanismos do legado descartados na migração.

## Descartadas por mudança de paradigma

### `BR-DESCARTAR-001` — Validação manual campo-a-campo de `payload` não tipado nos serviços
- **Origem:** `src/server.js`, `src/services/clients.js`, `src/services/settings.js`
- **Vinculado a paradigma:** sim (`procedural → híbrido com Pydantic na borda`)
- **Como o paradigma alvo absorve:** Modelos **Pydantic v2** nos routers FastAPI validam tipos, obrigatoriedade e formatos antes de invocar os serviços, gerando automaticamente o schema OpenAPI para futuros agentes de IA.

### `BR-DESCARTAR-002` — Guarda manual de sessão e injeção ad-hoc em roteador monolítico
- **Origem:** `src/server.js:146-148,90-91`
- **Vinculado a paradigma:** sim (`procedural → híbrido com FastAPI Depends()`)
- **Como o paradigma alvo absorve:** `APIRouter(dependencies=[Depends(require_session)])` e `Depends(get_provider)` / `Depends(get_email_provider)` substituem verificações manuais repetidas no roteador central.

## Descartadas por escopo / critério do brief
Nenhuma regra de negócio foi descartada por escopo (todas as 9 features do sistema estão incluídas).
