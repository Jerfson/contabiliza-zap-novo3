# Provedores WhatsApp

> Especificação funcional da unit `provedores-whatsapp` extraída de `src/services/provider.js` e `src/server.js`.

## Visão Geral
Abstrai o canal de envio de mensagens WhatsApp em dois provedores intercambiáveis: `LocalWhatsappProvider` (links `wa.me`) e `EvolutionWhatsappProvider` (API REST da Evolution API v2), com resolução dinâmica e fallback automático.

## Responsabilidades
- Gerar links `https://wa.me/<digitos>?text=<mensagem>` com texto URL-encoded.
- Operar em modo local (`whatsapp_local`) sem dependência externa.
- Testar conexão e enviar mensagens de texto via Evolution API v2 (`evolution_api`).
- Fazer fallback automático para `LocalWhatsappProvider` se a configuração Evolution estiver incompleta ou desativada.

## Regras de Negócio
- Se `provider_mode === 'evolution'` e `evolution_url`, `evolution_instance` e `evolution_api_key` estiverem preenchidos, usa `EvolutionWhatsappProvider`; caso contrário usa `LocalWhatsappProvider`. 🟢
- Timeout padrão de chamadas à Evolution API: `10000 ms` (10s). 🟢
- `testConnection` considera instância conectada apenas quando `state === 'open'`. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Gerar link `wa.me` e enviar no modo local | Must | `LocalWhatsappProvider.send` retorna `{ ok: true, channel: 'whatsapp_local', link }` |
| RF-02 | Enviar mensagem via Evolution API v2 | Should | `POST {baseUrl}/message/sendText/{instance}` com header `apikey` |
| RF-03 | Testar conexão com Evolution API | Should | `POST /api/settings/test-evolution` retorna `{ ok, state, message }` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Performance | Timeout de 10s nas chamadas HTTP à Evolution API | `src/services/provider.js:44,67,106` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado que provider_mode é "evolution" com URL, instância e API Key válidos
Quando resolveActiveProvider(db) é chamado e send() recebe HTTP 200 da Evolution API
Então retorna { ok: true, channel: "evolution_api", link }

Dado que falta a API Key nas configurações
Quando resolveActiveProvider(db) é chamado
Então faz fallback para LocalWhatsappProvider
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01 | Must | Modo padrão sem dependências externas |
| RF-02, RF-03 | Should | Integração automatizada com fallback local |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/provider.js` | `buildWhatsappLink`, `LocalWhatsappProvider`, `EvolutionWhatsappProvider`, `resolveActiveProvider` | 🟢 |
| `src/server.js` | `POST /api/settings/test-evolution` | 🟢 |
