---
schemaVersion: 1
generatedAt: "2026-11-27T10:08:00-03:00"
reversa:
  version: "1.3.6"
  kind: target_business_rules
  producedBy: curator
---

# Target Business Rules

> Curadoria das regras de negócio do legado (`_reversa_sdd/`) filtradas pelo `migration_brief.md` e `paradigm_decision.md` (Híbrido / `balanced`).

## Resumo
- **Total de regras analisadas:** 29
- **MIGRAR:** 24
- **DESCARTAR:** 2 (2 vinculadas a paradigma)
- **DECISÃO HUMANA:** 3

---

## 1. Regras a MIGRAR

| ID | Origem | Confiança | Regra | Nota de Paradigma |
|---|---|---|---|---|
| `BR-MIGRAR-001` | `autenticacao/requirements.md` | 🟢 | Sistema suporta apenas 1 usuário admin; novo `/api/auth/setup` retorna `409` | — |
| `BR-MIGRAR-002` | `autenticacao/requirements.md` | 🟢 | `username >= 3` chars e `password >= 8` chars | Validar via Pydantic na borda |
| `BR-MIGRAR-003` | `autenticacao/requirements.md` | 🟢 | Hash `scrypt` (`salt:hex`) com comparação em tempo constante | Compatível com hashes Node existentes |
| `BR-MIGRAR-004` | `autenticacao/requirements.md` | 🟢 | Sessão `balcao_session` em `auth_sessions` com TTL 24h e cookie `HttpOnly; SameSite=Lax` | — |
| `BR-MIGRAR-005` | `autenticacao/requirements.md` | 🟢 | Bloqueio `429` após 5 tentativas de login inválidas em 15 minutos | Ver `BR-HUMANA-002` sobre escopo em memória |
| `BR-MIGRAR-006` | `clientes/requirements.md` | 🟢 | `name` obrigatório (`400`) e `whatsapp` normalizado com DDI `55` (10–15 dígitos) | — |
| `BR-MIGRAR-007` | `clientes/requirements.md` | 🟢 | Unicidade de `whatsapp` normalizado (`409` em duplicidade) | — |
| `BR-MIGRAR-008` | `clientes/requirements.md` | 🟢 | `parseTags` normaliza para minúsculas e remove duplicatas | — |
| `BR-MIGRAR-009` | `clientes/requirements.md` | 🟢 | Exclusão de cliente com histórico em `dispatch_logs` inativa (`active = false`) ao invés de apagar | — |
| `BR-MIGRAR-010` | `importacao-csv/requirements.md` | 🟢 | Limite de CSV: `2 MB` e `2000` linhas; detecção automática de `,` ou `;` e aliases sem acento | — |
| `BR-MIGRAR-011` | `importacao-csv/requirements.md` | 🟢 | Preview classifica linhas em `valid`, `duplicate` (banco ou CSV) e `invalid`; commit grava apenas `valid` em transação | — |
| `BR-MIGRAR-012` | `certificado-a1/requirements.md` | 🟢 | Parsing `.pfx`/`.p12` (máx. `1 MB`) estritamente em memória sem persistir arquivo ou senha | Usar `cryptography` (PKCS#12) |
| `BR-MIGRAR-013` | `certificado-a1/requirements.md` | 🟢 | Extração ICP-Brasil (`CN` `NOME:DOCUMENTO`, `serialNumber`, `O`, `E`/`SAN`), seleção de certificado folha e validade | — |
| `BR-MIGRAR-014` | `templates/requirements.md` | 🟢 | Seed idempotente de 3 templates padrão + `Renovação de Certificado A1` | — |
| `BR-MIGRAR-015` | `templates/requirements.md` | 🟢 | Categorias permitidas: `maquininha`, `imposto`, `aviso`; placeholders `nome`, `empresa`, `competencia`, `vencimento`, `tipo` | — |
| `BR-MIGRAR-016` | `templates/requirements.md` | 🟢 | Exclusão de template vinculado a `reminder_rules` retorna `409` | — |
| `BR-MIGRAR-017` | `disparador/requirements.md` | 🟢 | Regras mensais aceitam `day_of_month` entre `1` e `28` | — |
| `BR-MIGRAR-018` | `disparador/requirements.md` | 🟢 | Idempotência de regras por `(rule_id, client_id, competence, status='enviado')` | — |
| `BR-MIGRAR-019` | `disparador/requirements.md` | 🟢 | Alertas de Certificado A1 em janelas `15/30/60` dias com urgência `vencido`, `critico` (`<=7d`), `atencao` | — |
| `BR-MIGRAR-020` | `disparador/requirements.md` | 🟢 | Alertas automáticos A1 por marcos (`[30,15,7,0]` + `expired`) com idempotência em `cert_alert_dispatches` | — |
| `BR-MIGRAR-021` | `provedores-whatsapp/requirements.md` | 🟢 | Fallback automático de `EvolutionWhatsappProvider` para `LocalWhatsappProvider` (`wa.me`) se configuração incompleta | Timeout 10s via `httpx` |
| `BR-MIGRAR-022` | `email-smtp/requirements.md` | 🟢 | Envio simultâneo de e-mail via SMTP (`starttls`/`tls`/`none`) quando habilitado e e-mail do cliente válido | Usar `smtplib` padrão |
| `BR-MIGRAR-023` | `configuracoes/requirements.md` | 🟢 | Mascaramento de `evolution_api_key` e `smtp_password` em `GET /api/settings` | — |
| `BR-MIGRAR-024` | `configuracoes/requirements.md` | 🟢 | Preservação de segredos existentes quando omitidos ou vazios em `PUT /api/settings` | — |

---

## 2. Regras DESCARTADAS (resumo)

> Detalhes completos em [discard_log.md](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/_reversa_sdd/migration/discard_log.md).

- `BR-DESCARTAR-001`: Parsing/validação manual de JSON `payload` sem schema nos handlers (vinculado a paradigma: **sim**).
- `BR-DESCARTAR-002`: Guarda inline `if (!session)` e resolução manual de dependências no roteador único (vinculado a paradigma: **sim**).

---

## 3. Itens para DECISÃO HUMANA

### `BR-HUMANA-001` — Retry automático para disparos com falha (`disparador`, 🔴 LACUNA / `GAP-01`)
- **Contexto:** Hoje falhas de envio ficam apenas registradas como `status = 'falhou'` em `dispatch_logs`.
- **Opções:** (A) Manter apenas o log de falha na v1 (paridade 1:1); (B) Adicionar fila de *retry* automático com backoff.
- **Recomendação do Curator:** **Opção A** na v1 (mantém paridade e simplicidade), deixando *retry* para a camada futura de workers/agentes de IA.

### `BR-HUMANA-002` — Escopo em memória do rate limit de login e agendador horário (`autenticacao`, `disparador`, 🔴 LACUNA / `GAP-02`)
- **Contexto:** Hoje `loginAttempts` e `setInterval` rodam na memória de processo único.
- **Opções:** (A) Manter em memória (single-worker `uvicorn`); (B) Persistir rate limit no SQLite e usar agendador externo.
- **Recomendação do Curator:** **Opção A** na v1 (deploy local single-worker), evoluindo se houver múltiplos workers.

### `BR-HUMANA-003` — Criptografia em repouso dos segredos em `app_settings` (`configuracoes`, 🟡 / `GAP-03`)
- **Contexto:** `evolution_api_key` e `smtp_password` ficam em texto claro no SQLite.
- **Opções:** (A) Manter compatível em texto claro com `data/balcao.sqlite` atual para transição paralela; (B) Cifrar com chave simétrica em variável de ambiente.
- **Recomendação do Curator:** **Opção A** durante a transição paralela (garante leitura do mesmo banco SQLite entre Node.js e Python).
