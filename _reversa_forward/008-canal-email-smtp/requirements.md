# Requirements: Canal de Envio por E-mail (SMTP)

> Identificador: `008-canal-email-smtp`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Adicionar o canal de envio por E-mail (SMTP, Simple Mail Transfer Protocol) ao sistema de lembretes contábeis, permitindo configurar servidor, porta, usuário, senha e remetente na aba Configurações, testar a conexão SMTP e enviar lembretes recorrentes e avisos avulsos para o e-mail cadastrado dos clientes com registro no histórico.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#7. Dependências externas` | Canal de mensageria externo (WhatsApp API / E-mail SMTP) abstraído atrás de interface de envio | 🟡 |
| `_reversa_sdd/sdd/client-management.md#6.1` | Cadastro de cliente já prevê campo opcional de e-mail | 🟡 |
| `_reversa_sdd/addenda/005-integracao-evolution-api.md#Impacto por artefato da extração` | Aba Configurações persiste credenciais mascaradas e oferece teste de conexão do provedor | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Enviar cobranças formais de guias, extratos e comunicados por e-mail além ou no lugar do WhatsApp | Configura os dados SMTP na aba Configurações, testa a conexão e dispara lembretes/avisos entregues na caixa de entrada do cliente |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** As credenciais SMTP (`smtp_host`, `smtp_port`, `smtp_secure`, `smtp_user`, `smtp_password`, `smtp_from`) devem ser persistidas em configurações do sistema, e a senha SMTP nunca deve ser retornada em texto claro nas consultas de leitura (deve ser mascarada/omitida mantendo o valor salvo quando não alterada). 🟢
   - Origem no legado: `_reversa_sdd/addenda/005-integracao-evolution-api.md`
   - Tipo: nova
2. **RN-02:** Falhas de conexão ou autenticação SMTP em um destinatário devem registrar o disparo no histórico com status `falhou` e a descrição do erro, sem interromper o processamento dos demais clientes do lote. 🟡
   - Origem no legado: `_reversa_sdd/sdd/reminder-dispatcher.md#7`
   - Tipo: nova
3. **RN-03:** O assunto do e-mail enviado deve identificar claramente o tipo/título do lembrete ou comunicado para o cliente. 🟡
   - Tipo: nova
4. **RN-04:** Quando o canal SMTP estiver habilitado (`smtp_enabled = true`) e configurado, todo disparo (regras recorrentes, avisos avulsos e alertas de Certificado A1) realiza **envio simultâneo automático**: dispara pelo provedor WhatsApp ativo e também pelo canal `email_smtp`, registrando cada canal separadamente no histórico. 🟢
   - Tipo: nova
5. **RN-05:** Quando um cliente elegível não possuir e-mail cadastrado durante um envio com SMTP ativo, o canal `email_smtp` deve registrar `status = 'falhou'` com motivo `"Cliente sem e-mail cadastrado"`, sem impedir o envio via WhatsApp nem o restante do lote. 🟢
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O usuário deve poder habilitar/desabilitar o envio simultâneo por E-mail (SMTP) e configurar os parâmetros SMTP (host, porta, segurança TLS/SSL, usuário, senha e e-mail remetente) na aba Configurações, com a senha mascarada após salva. | Must | Ao salvar configurações SMTP válidas com envio habilitado e recarregar a página, os campos aparecem preenchidos e a senha não é exposta em claro na resposta HTTP. | 🟢 |
| RF-02 | O usuário deve poder clicar em "Testar Conexão SMTP" na aba Configurações para verificar conectividade e autenticação com o servidor de e-mail antes de disparar. | Must | Dado servidor SMTP acessível e credenciais válidas, o teste retorna sucesso; se inacessível ou com credenciais inválidas, exibe mensagem de erro clara. | 🟡 |
| RF-03 | Quando o SMTP estiver habilitado, o sistema deve enviar automaticamente a mensagem renderizada por e-mail em conjunto com o disparo de WhatsApp, registrando o canal `email_smtp` no histórico (`enviado` ou `falhou` caso falte e-mail ou ocorra erro SMTP). | Must | Ao disparar para um cliente com e-mail válido e outro sem e-mail, ambos recebem tentativa via WhatsApp; no canal `email_smtp`, o primeiro é gravado como `enviado` e o segundo como `falhou` com motivo `"Cliente sem e-mail cadastrado"`. | 🟢 |
| RF-04 | O sistema deve aplicar timeout curto (até 10 segundos) nas tentativas de conexão e envio SMTP para não travar lotes de disparo. | Should | Se o servidor SMTP não responder em 10 segundos, o envio falha com registro de erro por timeout e o lote prossegue. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Segurança | Não retornar `smtp_password` em claro na leitura de configurações e validar formato de e-mail destinatário/remetente | `_reversa_sdd/addenda/005-integracao-evolution-api.md` | 🟢 |
| Resiliência | Timeout máximo de 10 segundos por envio e isolamento de falhas por destinatário | `_reversa_sdd/sdd/reminder-dispatcher.md#7` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Configuração e teste de conexão SMTP (RF-01, RF-02)
  Dado que o analista preencheu host, porta, usuário, senha e remetente na aba Configurações
  Quando salva as configurações e clica em "Testar Conexão SMTP"
  Então o sistema valida a conexão com o servidor e exibe o resultado sem expor a senha salva em claro

Cenário: Envio simultâneo por WhatsApp e SMTP com cliente sem e-mail (RF-03, RF-04)
  Dado que o SMTP está habilitado e há 2 clientes no disparo: um com e-mail válido e outro sem e-mail cadastrado
  Quando o disparo é executado
  Então ambos são registrados no canal WhatsApp ativo, o cliente com e-mail é registrado como "enviado" em "email_smtp" e o cliente sem e-mail é registrado como "falhou" em "email_smtp" com motivo "Cliente sem e-mail cadastrado"
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 e RF-02 (Configuração SMTP e teste de conexão) | Must | Pré-requisito para validar credenciais antes do uso |
| RF-03 (Provedor de envio SMTP e registro no histórico) | Must | Entrega principal do canal de e-mail |
| RF-04 (Timeout de 10s) | Should | Evita travamento de lotes |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Como o canal de E-mail (SMTP) deve coexistir com o WhatsApp no sistema?
  **R:** Envio simultâneo automático (toda vez que houver SMTP habilitado e configurado, envia WhatsApp e E-mail juntos).
- **Q:** Quando um cliente elegível para envio por E-mail não tiver e-mail cadastrado, o que o sistema deve fazer?
  **R:** Registrar no histórico com status `falhou` e motivo `"Cliente sem e-mail cadastrado"`.

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento de envio simultâneo e tratamento de cliente sem e-mail via `/reversa-clarify` | reversa |
