---
schemaVersion: 1
generatedAt: "2026-11-27T10:12:40-03:00"
reversa:
  version: "1.3.6"
  kind: target_domain_model
  producedBy: designer
---

# Target Domain Model

## Bounded Contexts e Entidades Principais

### 1. Identidade e Acesso
- **Entidades:** `AuthUser` (`id`, `username`, `password_hash`), `AuthSession` (`token`, `user_id`, `expires_at`).
- **Invariantes:** máximo 1 `AuthUser`; `username >= 3`, `password >= 8`; sessão válida por 24h; 5 falhas em 15min bloqueiam com `429`.

### 2. Gestão de Clientes e Certificados
- **Entidade:** `Client` (`id`, `name`, `company`, `whatsapp`, `email`, `document`, `cert_valid_until`, `tags`, `active`).
- **Value Objects:** `WhatsappNumber` (10–15 dígitos, DDI `55`), `ClientTags` (lowercase deduplicado), `A1CertificateMetadata` (extraído em memória, nunca persistido).
- **Invariantes:** `whatsapp` único; exclusão com logs apenas inativa (`active = False`); CSV limitado a 2 MB / 2000 linhas.

### 3. Mensageria e Disparos
- **Entidades:** `Template` (`id`, `title`, `category`, `body`), `ReminderRule` (`id`, `name`, `template_id`, `category`, `day_of_month`, `target_tag`, `active`), `DispatchLog`, `CertAlertDispatch`.
- **Invariantes:** `day_of_month` 1..28; template vinculado a regra não pode ser excluído; idempotência de regra por `(rule_id, client_id, competence, status='enviado')`; idempotência de alerta A1 por `(client_id, cert_valid_until, milestone)`.

### 4. Canais e Configurações
- **Entidade:** `AppSettings` (13 chaves de configuração).
- **Invariantes:** segredos mascarados na saída pública e preservados quando omitidos no `PUT`; fallback automático `Evolution -> Local` se configuração incompleta.

## Regras de Domínio (Rastreabilidade `BR-MIGRAR-*`)

| Regra | Local no Domínio Alvo |
|---|---|
| `BR-MIGRAR-001` .. `005` | `app/services/auth.py` + `app/schemas/auth.py` |
| `BR-MIGRAR-006` .. `009` | `app/services/clients.py` + `app/schemas/clients.py` |
| `BR-MIGRAR-010` .. `011` | `app/services/csv_import.py` |
| `BR-MIGRAR-012` .. `013` | `app/services/certificate.py` |
| `BR-MIGRAR-014` .. `016` | `app/core/db.py` + `app/services/templates.py` |
| `BR-MIGRAR-017` .. `020` | `app/services/rules.py` + `app/services/dispatcher.py` + `app/services/cert_alerts.py` |
| `BR-MIGRAR-021` .. `022` | `app/services/provider.py` + `app/services/smtp.py` |
| `BR-MIGRAR-023` .. `024` | `app/services/settings.py` + `app/schemas/settings.py` |

## Rastreabilidade para Legado

| Origem no Legado | Destino no Sistema Novo | Tipo de Mapeamento |
|---|---|---|
| `src/services/auth.js` | `app/services/auth.py` | 1-para-1 (com `AppError` extraído) |
| `src/services/clients.js` + `csv-import.js` + `certificate.js` | Contexto `Gestão de Clientes e Certificados` | Fundido por coesão |
| `src/services/dispatcher.js` | `rules.py` + `dispatcher.py` + `cert_alerts.py` | Dividido por coesão |
| `src/services/provider.js` + `smtp.js` + `settings.js` | Contexto `Canais e Configurações` | Agrupado |
| `src/server.js` | `app/main.py` + `app/routers/*` + `app/core/deps.py` | Dividido por router/infra |
