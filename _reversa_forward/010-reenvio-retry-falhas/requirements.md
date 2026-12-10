# Requirements: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Permitir que o operador do escritório contábil reenvie disparos que terminaram com status `falhou` no histórico de envios (individualmente ou em lote filtrado), além de executar retentativa automática no agendador horário quando um canal externo falha temporariamente. A funcionalidade resolve a lacuna operacional `GAP-01`, evitando retrabalho manual quando o provedor de WhatsApp ou o servidor de e-mail apresenta indisponibilidade momentânea.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/gaps.md` | `GAP-01`: ausência de fila de retentativa automática para envios com `status = 'falhou'` no módulo disparador | 🟢 |
| `_reversa_sdd/domain.md#glossario-de-dominio` | Registro de disparo (`dispatch_logs`) audita cada tentativa de envio por canal com status `agendado`, `enviado` ou `falhou` | 🟢 |
| `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` | Regra 5 garante idempotência de regra automática checando apenas `status = 'enviado'`, permitindo reenvio quando o status anterior foi `falhou` | 🟢 |
| `_reversa_sdd/domain.md#lacunas-identificadas` | Lacuna explícita: não há mecanismo de retentativa automática agendado para disparos que falharam | 🟢 |
| `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido` | Tabela `dispatch_logs` armazena `rule_id`, `client_id`, `template_id`, `category`, `competence`, `rendered_message`, `channel`, `status` e `sent_at` | 🟢 |
| `_reversa_sdd/code-analysis.md#8-dispatcher-srcservicesdispatcherjs` | Módulo disparador centraliza execução de regras mensais, avisos avulsos, alertas de certificado e listagem de logs | 🟢 |
| `_reversa_sdd/addenda/007-filtros-historico.md#resumo-da-entrega` | Aba Histórico de Envios suporta filtros por cliente, categoria, status, competência e período (`from`/`to`) | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Reenviar rapidamente lembretes que falharam por oscilação de rede ou provedor | Ao abrir o histórico filtrado por status `falhou`, o analista aciona o reenvio individual ou em lote sem recriar a mensagem manualmente |
| Administrador do Escritório | Garantir que falhas transitórias sejam recuperadas sem intervenção constante | O agendador horário reprocessa automaticamente disparos com falha até 3 vezes, atualizando o histórico |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Apenas registros de disparo com status `falhou` são elegíveis para reenvio manual ou automático; registros com status `enviado` ou `agendado` não devem ser reprocessados por esta funcionalidade. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` (Regra 5 — idempotência checa `status = 'enviado'`)
   - Tipo: nova
2. **RN-02:** O reenvio deve utilizar o canal original do registro (ou o provedor ativo correspondente, incluindo geração de link `wa.me` quando em modo local) e o texto já renderizado (`rendered_message`) armazenado no histórico, sem exigir nova seleção de template ou preenchimento de variáveis. 🟢
   - Origem no legado: `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido`
   - Tipo: nova
3. **RN-03:** Clientes inativos (`active = 0`) ou sem contato válido para o canal do registro (número de WhatsApp ausente ou e-mail ausente) não devem ter envio executado; o reenvio deve falhar com motivo explícito. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` (Regra 2)
   - Tipo: nova
4. **RN-04:** O reenvio (manual ou automático) deve atualizar o próprio registro original em `dispatch_logs` — atualizando `status` (`enviado` ou `falhou`) e `sent_at` para a data/hora da última tentativa — e incrementar o contador `retry_count` (iniciado em `0` na criação do log). 🟢
   - Origem no legado: `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido`
   - Tipo: nova
5. **RN-05:** O agendador horário existente deve executar retentativa automática em segundo plano para registros com `status = 'falhou'` cujo `retry_count < 3`. Após atingir `3` tentativas sem sucesso, o registro permanece com `status = 'falhou'` e deixa de ser reprocessado automaticamente, podendo ainda ser reenviado manualmente pelo operador. 🟢
   - Origem no legado: `_reversa_sdd/gaps.md` (`GAP-01`)
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve disponibilizar ação de reenvio individual para cada registro do histórico com status `falhou`. | Must | Dado um registro com status `falhou`, ao acionar o reenvio individual, o sistema executa o envio pelo canal registrado, incrementa `retry_count`, atualiza `status` e `sent_at` no registro e retorna o resultado. | 🟢 |
| RF-02 | O sistema deve disponibilizar ação de reenvio em lote para os registros com status `falhou` correspondentes aos filtros ativos no histórico (cliente, categoria, competência e período). | Must | Ao acionar o reenvio em lote com filtros aplicados, apenas os registros elegíveis com status `falhou` dentro do recorte filtrado são processados e o resumo retorna contagens de enviados e falhas. | 🟢 |
| RF-03 | A interface da aba Histórico de Envios deve exibir o botão de reenvio individual apenas nas linhas com status `falhou`, exibir a contagem de tentativas (`retry_count`) quando maior que zero e exibir um botão de reenvio em lote quando houver falhas visíveis ou filtradas. | Must | Linhas com status `enviado` não exibem botão de reenvio; após reenvio bem-sucedido, a listagem do histórico e os contadores são atualizados automaticamente. | 🟢 |
| RF-04 | O sistema deve rejeitar tentativas de reenvio para registros inexistentes, registros cujo status não seja `falhou` ou registros vinculados a cliente inativo/sem contato para o canal. | Must | Solicitações inválidas retornam erro explícito sem executar chamada ao provedor externo. | 🟢 |
| RF-05 | O agendador horário deve executar retentativa automática para disparos com `status = 'falhou'` e `retry_count < 3`. | Must | Durante o ciclo horário, registros elegíveis com `retry_count < 3` são reprocessados uma vez por ciclo, incrementando `retry_count` e atualizando `status` para `enviado` em caso de sucesso; registros com `retry_count >= 3` não são mais tentados automaticamente. | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | O reenvio em lote e a retentativa automática devem processar os itens respeitando o timeout de 10 segundos por chamada externa já adotado pelos provedores. | `_reversa_sdd/architecture.md#integracoes-externas` | 🟢 |
| Segurança | As rotas de reenvio devem exigir sessão autenticada válida, seguindo o controle de acesso administrativo único do sistema. | `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` (Regra 10) | 🟢 |
| Observabilidade | Cada execução de reenvio (individual, em lote ou automática) deve atualizar `sent_at`, `status` e `retry_count` no registro do histórico para auditoria pelo analista. | `_reversa_sdd/domain.md#glossario-de-dominio` | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Reenvio individual bem-sucedido de disparo com falha
  Dado que o analista está autenticado e existe um registro no histórico com status "falhou" e retry_count 0 para um cliente ativo com WhatsApp válido
  Quando o analista aciona o reenvio individual desse registro
  Então o sistema reenvia a mensagem armazenada pelo canal original
  E o registro é atualizado para status "enviado" com retry_count igual a 1

Cenário: Reenvio em lote respeitando filtros do histórico
  Dado que existem 3 registros com status "falhou" no histórico, sendo 2 da competência "2026-11" e 1 da competência "2026-10"
  Quando o analista filtra o histórico pela competência "2026-11" e aciona o reenvio em lote
  Então o sistema processa apenas os 2 registros da competência "2026-11"
  E retorna o total de sucessos e falhas do lote sem alterar o registro de "2026-10"

Cenário: Retentativa automática no agendador respeitando limite de 3 tentativas
  Dado que existe um registro com status "falhou" e retry_count igual a 2 e outro com retry_count igual a 3
  Quando o agendador horário executa o ciclo de retentativas
  Então o sistema tenta reenviar apenas o registro com retry_count igual a 2
  E ignora automaticamente o registro que já atingiu retry_count igual a 3

Cenário: Tentativa de reenvio para registro já enviado (caso negativo)
  Dado que existe um registro no histórico com status "enviado"
  Quando ocorre uma solicitação de reenvio para esse registro
  Então o sistema recusa a operação com mensagem de erro explícita
  E não dispara nova mensagem ao cliente

Cenário: Tentativa de reenvio para cliente inativo ou sem contato válido (caso negativo)
  Dado que existe um registro com status "falhou" vinculado a um cliente inativo
  Quando o analista aciona o reenvio individual desse registro
  Então o sistema impede o envio ao provedor externo
  E informa o motivo da recusa ao analista

Cenário: Reenvio em lote com histórico sem falhas (estado vazio)
  Dado que não há registros com status "falhou" para os filtros selecionados
  Quando o analista aciona o reenvio em lote
  Então o sistema retorna contagem zero de processados sem gerar erro
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Permite recuperação imediata de qualquer falha pontual diretamente pelo histórico |
| RF-02 | Must | Evita reenvio um a um quando ocorre queda temporária de provedor em disparos em massa |
| RF-03 | Must | Torna a funcionalidade acessível ao analista contábil na interface existente |
| RF-04 | Must | Garante integridade de dados e evita envio indevido para registros já concluídos ou clientes inativos |
| RF-05 | Must | Recupera falhas transitórias automaticamente no agendador horário sem intervenção manual |
| RNF de segurança e observabilidade | Must | Mantém proteção de acesso e rastreabilidade completa dos disparos |

## 9. Esclarecimentos

### Sessão 2026-11-27

- **Q:** Como o reenvio deve ser registrado no histórico (`dispatch_logs`)?
  **R:** Atualizar o registro original que falhou (`status` e `sent_at`) e incrementar um contador de tentativas (`retry_count`).
- **Q:** Além do reenvio manual pelo histórico, o sistema deve executar retentativa automática em segundo plano?
  **R:** Sim, automático no agendador horário existente, com máximo de 3 tentativas por disparo (`retry_count < 3`), mantendo o reenvio manual disponível mesmo após o limite.
- **Q:** Caso o canal original seja `whatsapp_local` (modo sem API externa, que gera link `wa.me`), como o reenvio deve se comportar?
  **R:** Seguir o provedor ativo normalmente (gerar link `wa.me` e registrar como `enviado` quando em modo local).

## 10. Lacunas

> Nenhuma lacuna pendente. Todas as dúvidas iniciais foram esclarecidas em `## 9. Esclarecimentos`.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-27 | Dúvidas resolvidas e integradas via `/reversa-clarify` | reversa |
