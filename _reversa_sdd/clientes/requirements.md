# Clientes

> Especificação funcional da unit `clientes` extraída de `src/services/clients.js`, `src/server.js` e `src/db.js`.

## Visão Geral
Gerencia o cadastro de clientes do escritório de contabilidade, garantindo normalização de números de WhatsApp, segmentação por tags, metadados de documento/certificado A1 e inativação segura quando há histórico de envios.

## Responsabilidades
- Listar clientes com filtros por busca textual (`search`), status (`all`, `active`, `inactive`) e `tag`.
- Cadastrar e atualizar clientes com validação de nome obrigatório e unicidade de WhatsApp normalizado.
- Normalizar números de WhatsApp brasileiros (prefixo `55`) e listas de tags em minúsculas sem duplicatas.
- Excluir fisicamente clientes sem disparos ou inativá-los logicamente quando houver histórico em `dispatch_logs`.

## Regras de Negócio
- `name` é obrigatório (`400` se vazio). 🟢
- `normalizeWhatsapp`: remove não-dígitos; exige entre 10 e 15 dígitos (`400` fora da faixa); números com 10 ou 11 dígitos recebem prefixo `55`. 🟢
- `whatsapp` normalizado é único na base; duplicidade em criação ou edição retorna `409`. 🟢
- `parseTags`: aceita array ou string separada por vírgulas, converte para minúsculas, remove espaços e deduplica. 🟢
- Ao excluir (`DELETE /api/clients/:id`), se `dispatch_logs` possuir `COUNT(*) > 0` para o `client_id`, o cliente é apenas marcado como `active = false` (`action: 'deactivated'`); caso contrário, é removido (`action: 'deleted'`). 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Listar clientes com filtros | Must | `GET /api/clients?search=&status=&tag=` retorna lista ordenada por `name ASC` |
| RF-02 | Cadastrar cliente | Must | `POST /api/clients` normaliza WhatsApp/tags, valida unicidade e retorna `201` |
| RF-03 | Atualizar cliente | Must | `PUT /api/clients/:id` valida existência (`404`), unicidade (`409`) e atualiza campos parciais |
| RF-04 | Excluir ou inativar cliente | Must | `DELETE /api/clients/:id` retorna `{ action: 'deactivated' \| 'deleted' }` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Integridade | Restrição `UNIQUE` em `clients.whatsapp` e preservação de logs via soft-delete | `src/db.js:23`, `src/services/clients.js:146-150` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado que um cliente informa WhatsApp "(11) 99999-0001"
Quando é enviado POST /api/clients com nome válido
Então o número é salvo como "5511999990001" e retorna HTTP 201

Dado que o cliente já possui registros em dispatch_logs
Quando é enviado DELETE /api/clients/:id
Então o cliente não é apagado, passa para active = false e retorna { action: "deactivated" }
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02, RF-03, RF-04 | Must | Entidade central consumida por regras, avisos avulsos, CSV e certificados |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/clients.js` | `normalizeWhatsapp`, `parseTags`, `listClients`, `getClientById`, `createClient`, `updateClient`, `deleteOrDeactivateClient` | 🟢 |
| `src/server.js` | Rotas `/api/clients` e `/api/clients/:id` | 🟢 |
| `src/db.js` | Tabela `clients` e `ensureClientCertificateColumns` | 🟢 |
