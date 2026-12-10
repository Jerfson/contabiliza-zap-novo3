# Templates — Design Técnico

> Design técnico da unit `templates` extraído de `src/services/templates.js` e `src/db.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| GET | `/api/templates` | Query `category?` | `Template[]` | 200, 401 |
| POST | `/api/templates` | `{ title, category, body }` | `Template` | 201, 400, 401 |
| POST | `/api/templates/preview` | `{ body, vars }` | `{ text, unknownVars }` | 200, 401 |
| PUT | `/api/templates/:id` | `{ title?, category?, body? }` | `Template` | 200, 400, 401, 404 |
| DELETE | `/api/templates/:id` | `id: number` | `{ deleted: true, id }` | 200, 401, 404, 409 |

## Fluxo Principal
1. `renderTemplate` aplica regex `/\{\{\s*([a-zA-Z0-9_]+)\s*\}\}/g`, normaliza a chave para minúsculas e substitui pelo valor ou preserva o placeholder se desconhecido.
2. Colapsa espaços horizontais múltiplos (`[ \t]{2,}`) por linha sem destruir quebras de linha.
3. CRUD persiste na tabela `templates` com `created_at` e `updated_at` ISO 8601.

## Fluxos Alternativos
- **Exclusão com regra vinculada:** `SELECT COUNT(*) FROM reminder_rules WHERE template_id = ?` > 0 lança `AppError(..., 409)`.

## Dependências
- `src/db.js` — tabelas `templates` e `reminder_rules`.
- `src/services/clients.js` — `AppError`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Seed automático idempotente na inicialização do banco | `src/db.js:127-180` | 🟢 |
| Template de renovação identificado por `title = 'Renovação de Certificado A1'` | `src/db.js:165`, `src/services/dispatcher.js:481` | 🟢 |

## Estado Interno
- Persistido na tabela `templates`.

## Observabilidade
- Preview retorna `unknownVars` explicitamente para feedback na interface.

## Riscos e Lacunas
- 🟡 A busca do template de renovação de certificado por título exato (`'Renovação de Certificado A1'`) pode falhar se o usuário renomear o título (há fallback de texto hardcoded no `dispatcher.js`).
