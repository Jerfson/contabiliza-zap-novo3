# Requirements: Aba de Configurações e Envio Real via Evolution API

> Identificador: `005-integracao-evolution-api`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Adicionar uma aba de Configurações no sistema para gerenciar o modo de envio (Local/Assistido vs. Evolution API), armazenar URL base, nome da instância e API Key, testar a conectividade com a instância WhatsApp e disparar mensagens reais em segundo plano com fallback seguro para o provedor local.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#7. Dependências externas` | Canal de mensageria abstraído atrás de interface de envio com fallback local | 🟡 |
| `_reversa_sdd/sdd/reminder-dispatcher.md#7` | Interface `MessageProvider` desacoplada para plugar WhatsApp API sem alterar regras de negócio | 🟡 |
| `_reversa_sdd/sdd/reminder-dispatcher.md#11` | Isolamento de falhas por destinatário gravando status `falhou` sem abortar lote | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Automatizar o envio real no WhatsApp sem clicar em links manualmente | Configura URL/Instância/Token na aba Configurações, clica em "Testar Conexão" e ativa o envio real |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O sistema deve persistir as configurações de envio (`provider_mode`: `local` | `evolution`, `evolution_url`, `evolution_instance`, `evolution_api_key`) no banco local e nunca expor a `evolution_api_key` integralmente em texto claro nas respostas GET (mascarar ou indicar se está configurada). 🟡
   - Tipo: nova
2. **RN-02:** Quando `provider_mode` for `local`, ou quando a configuração da Evolution API estiver incompleta, o sistema utiliza o provedor local (`wa.me`). Quando `provider_mode` for `evolution` e a requisição falhar/der timeout, o envio é registrado como `falhou` com o motivo do erro (mantendo o link `wa.me` disponível no histórico para reenvio manual). 🟡
   - Origem no legado: `_reversa_sdd/sdd/reminder-dispatcher.md#10`
   - Tipo: alterada
3. **RN-03:** O envio via Evolution API deve respeitar timeout curto (ex.: 10 segundos) para não travar lotes de disparo. 🟡
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O usuário deve poder acessar a aba **Configurações** para selecionar o modo de envio (`local` ou `evolution`) e informar `URL base`, `Nome da instância` e `API Key`. | Must | Ao salvar configurações válidas, elas persistem no banco e são aplicadas imediatamente nos próximos disparos. | 🟡 |
| RF-02 | O usuário deve poder clicar em **Testar Conexão** na aba Configurações, consultando o status da instância na Evolution API e exibindo se está conectada, desconectada ou inacessível. | Must | Dado servidor Evolution respondendo com estado `open`, o teste exibe "Instância conectada"; se inacessível, exibe erro claro. | 🟡 |
| RF-03 | Quando `provider_mode = 'evolution'`, o provedor de disparo deve enviar mensagens de texto via requisição HTTP POST para a Evolution API usando o número normalizado e o texto renderizado. | Must | Dado cliente com WhatsApp `5511999990000`, o provedor envia `number` e `text` para a API configurada e grava `channel = 'evolution_api'` e `status = 'enviado'` no histórico. | 🟡 |
| RF-04 | A UI deve mascarar a `API Key` salva ao carregar as configurações, permitindo alterá-la apenas se o usuário digitar uma nova chave. | Should | Ao recarregar a página Configurações, o campo API Key não exibe a chave em texto aberto, mantendo a salva se o campo for enviado vazio. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Segurança | Não retornar `evolution_api_key` em claro no `GET /api/settings` | Boas práticas de proteção de credenciais | 🟡 |
| Resiliência | Timeout de 10s por requisição à API externa e isolamento de falha por cliente no lote | `_reversa_sdd/sdd/reminder-dispatcher.md#7` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Teste de conexão bem-sucedido com Evolution API
  Dado que o analista preencheu URL, instância e API Key válidas
  Quando clica em "Testar Conexão"
  Então o sistema consulta o endpoint de estado da instância e exibe status conectado

Cenário: Fallback para modo local quando configurado como local ou incompleto
  Dado que o modo está como "local" (ou faltam credenciais da Evolution API)
  Quando um lembrete ou aviso é disparado
  Então o sistema utiliza o provedor local sem erro e gera o link wa.me no histórico
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 e RF-02 (Tela Configurações + Teste) | Must | Permite configurar e validar antes de disparar |
| RF-03 (Provedor Evolution API) | Must | Entrega o envio real automático |
| RF-04 (Mascaramento de API Key) | Should | Segurança básica de credencial |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Se o modo estiver como "Evolution API", mas a API falhar ou der timeout ao enviar para um cliente, o que o sistema deve registrar no histórico?
  **R:** Registrar como `falhou` (mantendo o motivo do erro e o link `wa.me` visível no histórico para reenvio manual).

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento sobre falha de envio via Evolution API via `/reversa-clarify` | reversa |
