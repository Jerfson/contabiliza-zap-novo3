# Investigation: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`

## 1. Estado atual observado no código Python

- **Banco (`app/core/db.py`):** usa `CREATE TABLE IF NOT EXISTS` no `executescript` inicial de `open_database`, com `PRAGMA foreign_keys = ON;`.
- **Regras (`app/services/dispatcher.py`):** `process_rules_for_date` resolve `comp_key` (`YYYY-MM`) via `get_competence_strings`, itera pelas regras ativas do dia e lista clientes ativos com `list_clients(db, status="active", tag=...)`.
- **Frontend (`public/index.html` e `public/app.js`):** navegação por abas (`data-tab="..."` em `#main-nav`, `switchTab(tab)`). Adicionar uma nova aba **Recebimentos** segue exatamente o mesmo padrão das abas existentes.

## 2. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| Tabela `client_receipts (client_id, competence)` | Simples, rápida (LEFT JOIN único), idempotente | Não distingue tipo de documento | **Adotada** (confirmada em `/reversa-clarify`) |
| Tabela por categoria | Granular por obrigação | Exige mais cliques no balcão | Descartada |
