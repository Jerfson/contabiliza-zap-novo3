# Lacunas Identificadas — balcão (ContabilizaZap)

> Gerado pelo **Reviewer** (Reversa) em 2026-11-27.

| ID | Severidade | Unit / Módulo | Descrição | Impacto na Migração |
|---|---|---|---|---|
| GAP-01 | Moderado | `disparador` | Sem fila de *retry* automático para envios com `status = 'falhou'` | Baixo para paridade; relevante para resiliência |
| GAP-02 | Moderado | `autenticacao` / `disparador` | Rate limit de login e agendador horário em memória de processo único | Relevante apenas se houver múltiplos workers |
| GAP-03 | Moderado | `configuracoes` | Segredos (`evolution_api_key`, `smtp_password`) sem criptografia em repouso no SQLite | Recomendável cifrar na nova stack |
| GAP-04 | Baixo | `autenticacao` | Sem token CSRF explícito além de `SameSite=Lax` | Baixo |
