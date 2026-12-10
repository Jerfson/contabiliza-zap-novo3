# Requirements: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Permitir que o operador do escritório contábil registre, por competência (`YYYY-MM`), quais clientes ativos já entregaram os documentos ou extratos solicitados, exibindo um painel/checklist de acompanhamento mensal e fazendo com que as regras automáticas pulem clientes que já cumpriram a entrega naquela competência.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/domain.md#glossario-de-dominio` | Competência é o mês/ano de referência fiscal/contábil (`YYYY-MM` no banco; `MM/YYYY` nas mensagens) | 🟢 |
| `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` | Regra 5 garante idempotência de regra automática checando `status = 'enviado'` por `(rule_id, client_id, competence)`, sem verificar se o cliente já entregou os documentos | 🟢 |
| `_reversa_sdd/architecture.md#modelo-de-dados-erd-embutido` | Tabela `clients` armazena `id`, `name`, `company`, `tags` e `active` (`1` ativo, `0` inativo) | 🟢 |
| `_reversa_sdd/code-analysis.md#4-clients-srcservicesclientsjs` | Módulo `clients` gerencia cadastro, ativação/inativação e filtros por tag/busca | 🟢 |
| `_reversa_sdd/code-analysis.md#8-dispatcher-srcservicesdispatcherjs` | `processRulesForDate` e `sendAdHoc` selecionam clientes ativos (e por `target_tag`) antes de disparar lembretes | 🟢 |
| `_reversa_sdd/addenda/010-reenvio-retry-falhas.md#resumo-da-entrega` | Retentativa automática reprocessa falhas de envio no ciclo horário sem checar entrega prévia de documentos | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Controlar quem já enviou documentos/extratos no mês e evitar cobranças repetidas | Ao receber o extrato de maquininha de um cliente no dia 3, o analista marca o cliente como "Recebido" na competência atual para que a regra automática do dia 10 não o cobre novamente |
| Administrador do Escritório | Acompanhar o percentual de clientes em dia na competência | No painel de acompanhamento da competência, o gestor filtra quem ainda está pendente e quem já entregou |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O registro de recebimento deve ser associado a um cliente existente e a uma competência válida no formato `YYYY-MM`, armazenando data/hora da confirmação e observação opcional. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#glossario-de-dominio`
   - Tipo: nova
2. **RN-02:** O operador deve poder marcar e desmarcar (reverter para pendente) o status de recebimento de um cliente em uma competência, preservando unicidade para evitar registros duplicados da mesma chave. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas`
   - Tipo: nova
3. **RN-03:** O controle de recebimento tem granularidade única por par `(cliente, competência)`, mantendo a marcação mensal simples e direta. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#glossario-de-dominio`
   - Tipo: nova
4. **RN-04:** As regras automáticas mensais devem pular automaticamente qualquer cliente que já esteja marcado como `recebido` na competência do disparo; disparos avulsos manuais continuam enviando normalmente para qualquer cliente selecionado. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` (Regra 5)
   - Tipo: alterada

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve permitir listar os clientes ativos para uma competência (`YYYY-MM`) com indicação de status (`pendente` ou `recebido`), data da baixa e filtro por tag, busca ou status de recebimento. | Must | Ao consultar a competência informada, todos os clientes ativos aparecem com status `pendente` por padrão ou `recebido` quando confirmados, respeitando os filtros aplicados. | 🟢 |
| RF-02 | O sistema deve permitir marcar um cliente como `recebido` em uma competência (com observação opcional) e reverter para `pendente` quando necessário. | Must | Ao confirmar o recebimento, o status passa a `recebido` com timestamp registrado; ao desmarcar, o registro volta para `pendente` sem afetar outras competências. | 🟢 |
| RF-03 | O sistema deve exibir contadores resumidos da competência selecionada (total de clientes ativos, recebidos e pendentes) na interface web. | Must | Os contadores são recalculados imediatamente após marcar ou desmarcar qualquer cliente na listagem. | 🟢 |
| RF-04 | O sistema deve pular automaticamente clientes marcados como `recebido` na competência durante a execução de regras automáticas mensais, mantendo disparos avulsos sem bloqueio. | Must | Quando um cliente está marcado como `recebido` na competência, a execução da regra automática não envia cobrança nem cria log de envio para esse cliente naquela competência; disparos avulsos continuam enviando normalmente. | 🟢 |
| RF-05 | O sistema deve rejeitar competência em formato inválido (diferente de `YYYY-MM`) ou cliente inexistente ao registrar/consultar recebimento. | Must | Solicitações com competência inválida retornam erro explícito (`400`) e cliente inexistente retorna `404`. | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | A consulta da lista de recebimentos por competência deve responder em uma única junção entre clientes ativos e registros de recebimento, sem consultas por item em laço. | `_reversa_sdd/architecture.md#camada-de-persistencia` | 🟢 |
| Segurança | Todas as rotas de consulta e alteração de recebimentos devem exigir sessão autenticada válida, seguindo o controle de acesso administrativo único do sistema. | `_reversa_sdd/domain.md#regras-de-negocio-implicitas-e-explicitas` (Regra 10) | 🟢 |
| Observabilidade | O registro de recebimento deve armazenar a data/hora em que foi confirmado (`received_at`) para rastreabilidade pelo escritório. | `_reversa_sdd/domain.md#glossario-de-dominio` | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Marcar e desmarcar recebimento de cliente em uma competência
  Dado que o analista está autenticado e existe um cliente ativo cadastrado
  Quando o analista marca o cliente como recebido na competência "2026-11" com observação "Extrato enviado por e-mail"
  Então a listagem da competência "2026-11" exibe o cliente com status "recebido" e a observação registrada
  E a competência "2026-12" continua exibindo o mesmo cliente como "pendente"

Cenário: Reverter recebimento para pendente
  Dado que o cliente está marcado como "recebido" na competência "2026-11"
  Quando o analista desmarca o recebimento do cliente para "2026-11"
  Então o status do cliente na competência "2026-11" volta para "pendente"

Cenário: Regra automática pula cliente que já entregou na competência
  Dado que existe uma regra mensal ativa e o cliente "Ana" está marcado como "recebido" na competência "2026-11"
  Quando o motor de regras executa os disparos para o dia configurado na competência "2026-11"
  Então o sistema não envia cobrança para "Ana"
  E envia normalmente para os demais clientes pendentes elegíveis

Cenário: Disparo avulso continua funcionando para cliente marcado como recebido
  Dado que o cliente "Ana" está marcado como "recebido" na competência "2026-11"
  Quando o analista dispara um aviso avulso selecionando "Ana"
  Então o sistema envia a mensagem avulsa normalmente para "Ana"

Cenário: Competência em formato inválido ou cliente inexistente (caso negativo)
  Dado que o analista tenta registrar recebimento com competência "11/2026"
  Quando envia a solicitação ao sistema
  Então o sistema recusa a operação com erro explícito indicando o formato esperado "YYYY-MM"
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Visibilidade de quem já entregou e quem falta entregar na competência |
| RF-02 | Must | Ação principal de dar baixa e corrigir eventuais marcações equivocadas |
| RF-03 | Must | Facilita acompanhamento rápido do fechamento mensal na interface |
| RF-04 | Must | Evita o principal incômodo operacional: cobrar cliente que já enviou os documentos |
| RF-05 | Must | Garante consistência dos dados de competência e integridade referencial |
| RNF de desempenho, segurança e observabilidade | Must | Mantém padrão arquitetural e controle de acesso do sistema |

## 9. Esclarecimentos

### Sessão 2026-11-27

- **Q:** Qual deve ser a granularidade do controle de recebimento?
  **R:** Único por `(cliente, competência)`.
- **Q:** Como os disparos devem tratar clientes já marcados como `recebido` na competência?
  **R:** Regras automáticas pulam automaticamente quem já está `recebido` na competência; disparos avulsos continuam enviando normalmente.

## 10. Lacunas

> Nenhuma lacuna pendente. Todas as dúvidas iniciais foram esclarecidas em `## 9. Esclarecimentos`.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-27 | Dúvidas resolvidas e integradas via `/reversa-clarify` | reversa |
