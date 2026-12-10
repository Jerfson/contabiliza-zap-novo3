# Clientes — Design Técnico

> Design técnico da unit `clientes` extraído de `src/services/clients.js`, `src/server.js` e `src/db.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| GET | `/api/clients` | Query `search`, `status`, `tag` | `Client[]` | 200, 401 |
| POST | `/api/clients` | `{ name, company?, whatsapp, email?, document?, cert_valid_until?, tags?, active? }` | `Client` | 201, 400, 401, 409 |
| PUT | `/api/clients/:id` | Campos parciais de `Client` | `Client` | 200, 400, 401, 404, 409 |
| DELETE | `/api/clients/:id` | `id: number` | `{ action: 'deactivated' \| 'deleted', ... }` | 200, 401, 404 |

| Símbolo | Assinatura | Retorno | Observação |
|---|---|---|---|
| `normalizeWhatsapp` | `(raw: string)` | `string` | Prefixa `55` se 10–11 dígitos; `AppError(400)` fora de 10–15 |
| `parseTags` | `(input: string[] \| string)` | `string[]` | Lowercase, trim e deduplicação |
| `listClients` | `(db, { search, status, tag })` | `Client[]` | Ordenado por `name ASC`; filtragem em memória |
| `deleteOrDeactivateClient` | `(db, id)` | `{ action, client \| id }` | Checa `dispatch_logs` antes de excluir |

## Fluxo Principal
1. `createClient` valida `name` e normaliza `whatsapp` e `tags`.
2. Consulta `SELECT id FROM clients WHERE whatsapp = ?`; se existir, lança `AppError(..., 409)`.
3. Insere em `clients` com `tags` serializado como JSON string e retorna `getClientById`.

## Fluxos Alternativos
- **Exclusão com histórico:** `deleteOrDeactivateClient` encontra `logsCount > 0` e chama `updateClient(db, id, { active: false })`.
- **Atualização de WhatsApp duplicado:** `updateClient` verifica `whatsapp = ? AND id != ?` e lança `409`.

## Dependências
- `src/db.js` — tabela `clients` e `dispatch_logs` (consulta de vínculo na exclusão).

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Armazenamento de `tags` como JSON text na coluna `clients.tags` | `src/db.js:27`, `src/services/clients.js:43,107` | 🟢 |
| Soft-delete automático apenas quando há logs vinculados | `src/services/clients.js:146-153` | 🟢 |

## Estado Interno
- Sem estado em memória; persistência integral na tabela `clients`.

## Observabilidade
- Erros de validação e conflito retornam JSON `{ error }` via `AppError`.

## Riscos e Lacunas
- 🟡 Filtragem (`search`, `status`, `tag`) é feita em memória após `SELECT * FROM clients`, o que pode degradar em bases com dezenas de milhares de clientes.
