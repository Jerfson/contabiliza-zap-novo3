# Requirements: Conexão QR Code e Webhook 1-Clique da Evolution API

> Identificador: `013-evolution-qrcode-webhook-ui`
> Data: `2026-11-27`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Centralizar a gestão da conexão WhatsApp (criação automática da instância se ausente, geração/exibição de QR Code, status ao vivo e desconexão) e a configuração automática do webhook da Evolution API diretamente na aba **Configurações**, eliminando a necessidade de acessar o painel externo da Evolution API no dia a dia.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/architecture.md#integracoes-externas` | Integração existente com Evolution API v2 via HTTP/JSON (`apikey`) com timeout de 10s | 🟢 |
| `_reversa_sdd/code-analysis.md#9-provider-srcservicesproviderjs` | `EvolutionWhatsappProvider` já consulta `GET /instance/connectionState/{instance}` e envia via `POST /message/sendText/{instance}` | 🟢 |
| `_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs` | Configurações e segredos são persistidos em `app_settings` com mascaramento na API pública | 🟢 |
| `_reversa_sdd/addenda/012-webhook-evolution-conferencia.md#resumo-da-entrega` | Endpoint `POST /api/webhooks/evolution` já recebe `messages.upsert` protegido por `evolution_webhook_secret` | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Administrador do Escritório | Conectar o WhatsApp e ativar o webhook sem sair do ContabilizaZap | Na aba Configurações, o administrador clica em **Conectar WhatsApp (QR Code)**, escaneia o QR Code na própria tela e clica em **Ativar Webhook** para registrar a URL e o evento `MESSAGES_UPSERT` na Evolution API |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Todas as operações de gestão de instância e webhook devem utilizar as credenciais salvas em `app_settings` (`evolution_url`, `evolution_instance`, `evolution_api_key`), exigindo que URL, instância e API Key estejam preenchidas. 🟢
   - Origem no legado: `_reversa_sdd/code-analysis.md#9-provider-srcservicesproviderjs`
   - Tipo: nova
2. **RN-02:** O QR Code retornado pela Evolution API (`base64` ou `code`) deve ser exibido na aba Configurações apenas sob demanda e acompanhado do estado atual da instância (`open`, `connecting`, `close`). 🟢
   - Tipo: nova
3. **RN-03:** Ao solicitar conexão (QR Code) para uma instância que ainda não existe na Evolution API (`404`), o sistema deve criá-la automaticamente (`POST /instance/create` com integração WhatsApp Baileys) e em seguida obter e retornar o QR Code. 🟢
   - Tipo: nova
4. **RN-04:** A aba Configurações deve exibir um campo editável para a URL de callback do webhook, pré-preenchido por padrão com `http://host.docker.internal:3000/api/webhooks/evolution` (compatível com Docker Desktop local), anexando `?secret=<token>` automaticamente quando `evolution_webhook_secret` estiver configurado. 🟢
   - Origem no legado: `_reversa_sdd/addenda/012-webhook-evolution-conferencia.md`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve disponibilizar ação para iniciar conexão da instância na Evolution API (criando-a automaticamente se retornar `404`) e obter o QR Code (ou status caso já conectada). | Must | Quando a instância está desconectada, retorna os dados do QR Code para exibição na tela; se não existir, cria e retorna o QR Code; quando já está `open`, informa que já está conectada. | 🟢 |
| RF-02 | O sistema deve disponibilizar ação para desconectar/encerrar a sessão da instância na Evolution API. | Should | Ao acionar desconexão, a chamada é enviada à Evolution API e o status na tela é atualizado para desconectado. | 🟢 |
| RF-03 | O sistema deve disponibilizar ação de 1 clique para configurar o webhook na Evolution API apontando para a URL informada (anexando `secret` quando configurado) com o evento `MESSAGES_UPSERT`. | Must | Ao acionar, a Evolution API recebe a configuração de webhook e a tela exibe confirmação de sucesso ou erro detalhado. | 🟢 |
| RF-04 | A aba Configurações deve exibir badge de status da instância Evolution API, painel de QR Code na própria tela, campo editável de URL do webhook e botão de configuração automática do webhook. | Must | O usuário consegue conectar o WhatsApp e ativar o webhook sem abrir o painel externo da Evolution API. | 🟢 |
| RF-05 | O sistema deve rejeitar solicitações quando `evolution_url`, `evolution_instance` ou `evolution_api_key` estiverem ausentes, retornando erro `400` claro sem realizar chamada externa. | Must | Campos obrigatórios vazios retornam erro `400` legível na interface. | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Todas as chamadas à Evolution API devem respeitar timeout de `10` segundos, evitando travar a interface caso o container esteja desligado. | `_reversa_sdd/architecture.md#integracoes-externas` | 🟢 |
| Segurança | As novas rotas devem exigir sessão autenticada (`require_session`) e nunca expor `evolution_api_key` nem `evolution_webhook_secret` ao frontend nas respostas. | `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Gerar QR Code para instância desconectada ou inexistente na tela Configurações
  Dado que o administrador está autenticado e salvou URL, instância e API Key da Evolution API
  Quando aciona "Conectar WhatsApp (QR Code)" e a instância retorna 404 ou imagem base64 do QR Code
  Então o sistema cria a instância se necessário e exibe o QR Code na tela para leitura pelo celular

Cenário: Configurar webhook na Evolution API com 1 clique
  Dado que URL, instância, API Key e token secreto do webhook estão configurados
  Quando o administrador aciona "Ativar Webhook na Evolution" com a URL de callback informada
  Então o sistema envia a URL com o segredo e o evento MESSAGES_UPSERT para a Evolution API
  E exibe confirmação na tela Configurações

Cenário: Tentativa de conectar sem credenciais configuradas (caso negativo)
  Dado que a API Key ou URL da Evolution API não está preenchida
  Quando o administrador aciona "Conectar WhatsApp (QR Code)" ou "Ativar Webhook"
  Então o sistema recusa a operação com erro 400 explicando os campos faltantes
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Elimina a necessidade de abrir o painel da Evolution para criar instância e escanear QR Code |
| RF-03 | Must | Elimina a configuração manual de URL/evento de webhook fora do sistema |
| RF-04 | Must | Centraliza a experiência na aba Configurações |
| RF-05 | Must | Evita falhas silenciosas quando credenciais ainda não foram salvas |
| RF-02 | Should | Permite trocar de número/aparelho direto pela interface |

## 9. Esclarecimentos

### Sessão 2026-11-27

- **Q:** Se a instância informada ainda não existir na Evolution API (`404`), o sistema deve criá-la automaticamente?
  **R:** Sim, criar automaticamente a instância na Evolution API (`POST /instance/create`) e já retornar o QR Code.
- **Q:** Como deve funcionar a URL de callback enviada ao clicar em **Ativar Webhook**?
  **R:** Campo editável na tela, pré-preenchido com `http://host.docker.internal:3000/api/webhooks/evolution` (anexando `?secret=` automaticamente quando houver token configurado).

## 10. Lacunas

> Nenhuma lacuna pendente. Todas as dúvidas iniciais foram esclarecidas em `## 9. Esclarecimentos`.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-27 | Dúvidas resolvidas e integradas via `/reversa-clarify` | reversa |
