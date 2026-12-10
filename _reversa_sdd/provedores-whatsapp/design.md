# Provedores WhatsApp — Design Técnico

> Design técnico da unit `provedores-whatsapp` extraído de `src/services/provider.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| POST | `/api/settings/test-evolution` | `{ evolution_url?, evolution_instance?, evolution_api_key? }` | `{ ok, state, message }` | 200, 401 |

| Símbolo | Assinatura | Retorno | Observação |
|---|---|---|---|
| `buildWhatsappLink` | `(whatsapp: string, message: string)` | `string` | `https://wa.me/{digits}?text={encoded}` |
| `LocalWhatsappProvider.send` | `({ client, message })` | `Promise<{ ok, channel, link \| error }>` | Suporta `simulateFailure` para testes |
| `EvolutionWhatsappProvider.testConnection` | `()` | `Promise<{ ok, state, message }>` | `GET /instance/connectionState/{instance}` |
| `EvolutionWhatsappProvider.send` | `({ client, message })` | `Promise<{ ok, channel, link \| error }>` | `POST /message/sendText/{instance}` |

## Fluxo Principal
1. `resolveActiveProvider(db)` lê `getRawSettings(db)`.
2. Retorna `EvolutionWhatsappProvider` se `provider_mode === 'evolution'` e credenciais completas; senão `LocalWhatsappProvider`.

## Fluxos Alternativos
- **Campos incompletos em `testConnection`:** Retorna `{ ok: false, state: 'unconfigured' }` sem chamada de rede.
- **Erro HTTP ou timeout:** Captura exceção e retorna `{ ok: false, channel, error }` sem derrubar o loop de disparos.

## Dependências
- `src/services/settings.js` — `getRawSettings`.
- `globalThis.fetch` (injetável para testes).

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Injeção de `fetchImpl` para testes unitários sem rede | `src/services/provider.js:44,137` | 🟢 |

## Estado Interno
- Stateless; lê configuração do SQLite quando resolvido.

## Observabilidade
- Erros retornados no objeto `{ ok: false, error }` e gravados em `dispatch_logs`.

## Riscos e Lacunas
- 🟡 Não há tratamento específico de rate limiting (HTTP 429) da Evolution API além de registrar a falha no log.
