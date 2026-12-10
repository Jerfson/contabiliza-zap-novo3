# Relatório de Confiança Final — balcão (ContabilizaZap)

> Gerado pelo **Reviewer** (Reversa) em 2026-11-27 (`doc_level: essencial`).

## Resumo Geral

- **Units revisadas:** 9 (`autenticacao`, `clientes`, `importacao-csv`, `certificado-a1`, `templates`, `disparador`, `provedores-whatsapp`, `email-smtp`, `configuracoes`)
- **Total de artefatos de unit:** 27 (100% dos 3 arquivos canônicos presentes em todas as units)
- **Revisão cruzada (Codex):** Não aplicável (`doc_level: essencial`)

## Contagem por Spec

| Unit / Artefato | 🟢 Confirmado | 🟡 Inferido | 🔴 Lacuna | Confiança |
|---|---:|---:|---:|---:|
| `autenticacao` | 10 | 1 | 2 | 77% |
| `clientes` | 9 | 1 | 0 | 90% |
| `importacao-csv` | 8 | 1 | 0 | 89% |
| `certificado-a1` | 9 | 1 | 0 | 90% |
| `templates` | 9 | 1 | 0 | 90% |
| `disparador` | 11 | 0 | 2 | 85% |
| `provedores-whatsapp` | 7 | 1 | 0 | 88% |
| `email-smtp` | 8 | 1 | 0 | 89% |
| `configuracoes` | 8 | 1 | 0 | 89% |
| **Total** | **79** | **8** | **4** | **87%** |

## Lacunas Consolidadas (`doc_level: essencial`)

1. 🔴 **Rate limit e agendador em memória** (`autenticacao`, `disparador`): Reinícios do processo zeram tentativas de login e dependem de instância única.
2. 🔴 **Ausência de retry automático em falhas de disparo** (`disparador`): Disparos com `status = 'falhou'` não possuem fila de reenvio.
3. 🔴 **Proteção CSRF explícita** (`autenticacao`): Depende apenas de `SameSite=Lax` no cookie.
4. 🟡 **Armazenamento de segredos sem criptografia em repouso** (`configuracoes`): `evolution_api_key` e `smtp_password` são salvos em texto claro no SQLite.
