---
schemaVersion: 1
generatedAt: "2026-11-27T10:10:00-03:00"
reversa:
  version: "1.3.6"
  kind: migration_strategy
  producedBy: strategist
---

# Migration Strategy

> Avaliação de estratégias de migração para o **balcão (ContabilizaZap)** de Node.js para Python 3.12+ / FastAPI.

## Síntese do Contexto
- **Tamanho do legado:** Enxuto (9 features, 12 módulos, 8 tabelas SQLite, 2 integrações externas).
- **Apetite derivado:** `balanced` (Opção 3 — Híbrido).
- **Gap de paradigma:** Médio (`procedural → FastAPI DI + Pydantic na borda`).
- **Restrições do brief:** Código Node.js original intacto durante a transição; compatibilidade com `data/balcao.sqlite` e `public/`.

## Estratégias Avaliadas

### 1. Parallel Build + Cutover Controlado (**RECOMENDADA**)
- **Descrição:** Construir o novo backend FastAPI em pasta paralela (`app/`, `tests_py/`) compartilhando o mesmo contrato de `public/` e schema SQLite, validar paridade completa offline/em porta paralela, e então chavear o processo principal para Python.
- **Adequação ao apetite (`balanced`):** Alta.
- **Adequação ao gap (`médio`):** Alta — permite validar contratos Pydantic e `Depends()` sem pressa.
- **Custo / Tempo / Risco:** Baixo custo, entrega rápida, risco baixo (rollback em < 1 min).
- **Prós:** Não toca em `src/`; rollback imediato; testa paridade contra `data/balcao.sqlite` antes do cutover.
- **Contras:** Durante a construção coexistem dois runtimes (Node.js e Python) no repositório.

### 2. Strangler Fig via Proxy Reverso
- **Descrição:** Subir FastAPI atrás de Nginx/Caddy e migrar rotas `/api/*` grupo a grupo enquanto Node.js responde o restante.
- **Adequação ao apetite (`balanced`):** Média.
- **Custo / Tempo / Risco:** Custo operacional alto para um sistema pequeno (exige proxy + gestão de sessão compartilhada entre dois processos escrevendo no mesmo SQLite).
- **Prós:** Migração gradual por endpoint.
- **Contras:** Contenção de escrita no SQLite entre dois processos simultâneos e infraestrutura extra desnecessária.

### 3. Big Bang In-Place (Descartada)
- **Motivo do descarte:** Substituir `src/` diretamente viola a restrição do brief de manter o sistema original intacto e funcional durante a transição.

## Recomendação
Adotar **Parallel Build + Cutover Controlado**: construir `app/` em paralelo, validar 100% dos testes de paridade com `pytest` e só então desligar `node src/server.js` e iniciar `uvicorn`.
