# Requirements: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Integrar o sistema ao webhook de entrada da Evolution API para detectar automaticamente quando um cliente cadastrado envia documentos (anexos) via WhatsApp, colocando-o no status intermediário `em_conferencia` na competência atual. Na aba Recebimentos, o analista poderá aprovar (`recebido`), rejeitar voltando para `pendente` ou rejeitar disparando aviso de reenvio ao cliente.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/architecture.md#integracoes-externas` | Integração existente com Evolution API v2 via HTTP/JSON (`apikey`) com timeout de 10s e fallback local (`wa.me`) | 🟢 |
| `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` | Regra 1 define normalização e unicidade de WhatsApp (`55 + DDD + número`) na tabela `clients` | 🟢 |
| `_reversa_sdd/addenda/011-recebimento-por-competencia.md#resumo-da-entrega` | Tabela `client_receipts` controla recebimentos por `(client_id, competence)` e faz `process_rules_for_date` pular clientes recebidos | 🟢 |
| `_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs` | Módulo `settings` armazena configurações e segredos mascarados em `app_settings` | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Receber sinalização automática quando o cliente manda arquivo no WhatsApp e barrar arquivos errados | O cliente envia um PDF no WhatsApp; o webhook marca `em_conferencia`, o analista confere no WhatsApp e aprova ou rejeita com aviso de reenvio |
| Administrador do Escritório | Proteger o endpoint de webhook contra chamadas não autorizadas | O administrador configura um token secreto nas Configurações para validar as chamadas recebidas da Evolution API |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O endpoint de webhook deve validar o token secreto configurado em `app_settings` (quando definido) antes de processar qualquer evento; requisições sem token válido devem ser rejeitadas (`401`). 🟢
   - Origem no legado: `_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs`
   - Tipo: nova
2. **RN-02:** O webhook deve ignorar mensagens enviadas pelo próprio escritório (`fromMe = true`), eventos de grupos (`@g.us`) e remetentes cujo número normalizado não corresponda a um cliente ativo em `clients`. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` (Regra 1)
   - Tipo: nova
3. **RN-03:** O controle de recebimento em `client_receipts` passa a suportar o status intermediário `in_review` (`em_conferencia`) além de `received` (`recebido`); clientes em `in_review` ou `received` são pulados pelas regras automáticas mensais para evitar cobrança imediata enquanto o analista confere. 🟢
   - Origem no legado: `_reversa_sdd/addenda/011-recebimento-por-competencia.md#impacto-por-artefato-da-extracao`
   - Tipo: alterada
4. **RN-04:** Ao rejeitar um recebimento em conferência (`in_review` → `pending`), o envio da mensagem de aviso no WhatsApp solicitando reenvio ao cliente é opcional na interface (**Rejeitar** apenas volta para pendente; **Rejeitar e avisar** volta para pendente e dispara a mensagem padrão ao cliente). 🟢
   - Tipo: nova
5. **RN-05:** O webhook deve mover o cliente para `in_review` apenas quando a mensagem recebida contiver anexo de documento ou imagem (`documentMessage`, `imageMessage`, `documentWithCaptionMessage`); mensagens apenas de texto livre são ignoradas sem alterar o status de recebimento. 🟢
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve expor um endpoint de webhook (`POST /api/webhooks/evolution`) para receber eventos de mensagens da Evolution API, validando token secreto configurável. | Must | Chamadas com token válido retornam `200` e processam o evento; chamadas com token inválido quando o segredo está configurado retornam `401`. | 🟢 |
| RF-02 | Ao identificar mensagem com anexo de cliente ativo na competência atual, o webhook deve registrar ou atualizar `client_receipts` com status `in_review`, preservando clientes já marcados como `received`. | Must | Se o cliente estava `pending`, passa a `in_review` na competência atual; se já estava `received`, permanece `received` sem regressão; mensagens sem anexo são ignoradas. | 🟢 |
| RF-03 | A aba Recebimentos deve exibir o status `Em conferência` (com filtro e contador próprio) e oferecer os botões **Aprovar** (`received`), **Rejeitar** (`pending`) e **Rejeitar e avisar**. | Must | Ao aprovar, o status passa para `received`; ao rejeitar, a marcação volta para `pending` para que o cliente volte a ser elegível nas regras automáticas. | 🟢 |
| RF-04 | Ao acionar **Rejeitar e avisar** em um item em conferência, o sistema deve reverter para `pending` e enviar aviso ao cliente pelo provedor ativo de WhatsApp, registrando em `dispatch_logs`. | Must | O status volta para `pending`, a mensagem padrão pedindo reenvio é disparada e um registro é gravado em `dispatch_logs`. | 🟢 |
| RF-05 | A tela de Configurações deve permitir visualizar/definir o token secreto do webhook da Evolution API (mascarado após salvo, seguindo o padrão dos demais segredos). | Must | Ao salvar configurações com token em branco após já definido, o token existente é preservado. | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | O endpoint de webhook deve responder em menos de 500 ms para eventos ignorados ou de atualização local, evitando timeout na Evolution API. | `_reversa_sdd/architecture.md#camada-de-persistencia` | 🟢 |
| Segurança | O token secreto do webhook deve ser mascarado nas respostas públicas de `/api/settings` e validado em tempo constante (`hmac.compare_digest`). | `_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs` | 🟢 |
| Observabilidade | Eventos processados pelo webhook que alteram status devem registrar observação legível (`notes`) e timestamp (`received_at`) em `client_receipts`. | `_reversa_sdd/addenda/011-recebimento-por-competencia.md` | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Webhook recebe documento de cliente ativo e marca como Em conferência
  Dado que existe um cliente ativo com WhatsApp "5511999990001" e status "pending" na competência atual
  Quando a Evolution API envia um evento "messages.upsert" válido com anexo vindo de "5511999990001@s.whatsapp.net"
  Então o sistema retorna 200
  E o cliente passa para o status "in_review" na competência atual

Cenário: Webhook ignora mensagem apenas de texto sem anexo
  Dado que existe um cliente ativo com status "pending" na competência atual
  Quando a Evolution API envia um evento "messages.upsert" contendo apenas texto "bom dia"
  Então o sistema retorna 200 com indicação de ignorado
  E o cliente permanece com status "pending"

Cenário: Webhook não rebaixa cliente já aprovado como Recebido
  Dado que o cliente já está marcado como "received" na competência atual
  Quando chega um novo anexo dele pelo webhook
  Então o sistema mantém o status "received" sem voltar para "in_review"

Cenário: Analista rejeita e avisa cliente em conferência
  Dado que o cliente está com status "in_review" na competência atual
  Quando o analista aciona "Rejeitar e avisar"
  Então o status do cliente volta para "pending" na competência atual
  E uma mensagem solicitando reenvio é disparada e registrada no histórico

Cenário: Token secreto inválido no webhook (caso negativo)
  Dado que o token secreto do webhook está configurado nas Configurações
  Quando uma requisição chega em POST /api/webhooks/evolution com token incorreto
  Então o sistema retorna 401 e não altera nenhum registro

Cenário: Mensagem própria (fromMe) ou de número desconhecido é ignorada
  Dado que chega um evento do webhook com "fromMe = true" ou de um número não cadastrado
  Quando o sistema processa o payload
  Então o sistema retorna 200 com indicação de ignorado e não cria registro em client_receipts
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Porta de entrada segura para os eventos da Evolution API |
| RF-02 | Must | Automatiza a sinalização sem sobrescrever entregas já confirmadas |
| RF-03 | Must | Dá controle humano ao analista para aprovar ou barrar arquivos errados |
| RF-04 | Must | Agiliza o pedido de reenvio quando o cliente manda documento errado |
| RF-05 | Must | Permite configurar e proteger o webhook sem editar arquivos manualmente |

## 9. Esclarecimentos

### Sessão 2026-11-27

- **Q:** Ao rejeitar um documento em conferência, como deve funcionar o aviso no WhatsApp?
  **R:** Opcional na tela: **Rejeitar** apenas volta para `pending`; **Rejeitar e avisar** volta para `pending` e dispara mensagem padrão ao cliente.
- **Q:** Quais mensagens recebidas pelo webhook devem colocar o cliente em `Em conferência`?
  **R:** Apenas mensagens com anexo (`documentMessage`, `imageMessage`, `documentWithCaptionMessage`); mensagens de texto livre são ignoradas.

## 10. Lacunas

> Nenhuma lacuna pendente. Todas as dúvidas iniciais foram esclarecidas em `## 9. Esclarecimentos`.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-27 | Dúvidas resolvidas e integradas via `/reversa-clarify` | reversa |
