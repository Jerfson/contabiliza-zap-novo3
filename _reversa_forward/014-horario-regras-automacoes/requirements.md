# Requirements: Horário de Envio nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Permitir que o operador configure um horário de envio (`HH:MM`), além do dia do mês (`1` a `28`), ao criar regras recorrentes na aba **Automações**. O agendador automático passa a verificar as regras em intervalos de 60 segundos e só dispara uma regra no dia configurado quando o horário atual atingir ou ultrapassar o horário definido, facilitando tanto a operação programada quanto testes rápidos em produção.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/domain.md#Glossário de Domínio` | Regra Automática definida apenas por `day_of_month` entre `1` e `28`, template e `target_tag` | 🟢 |
| `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` | Regra 4 (dia entre `1` e `28`) e Regra 5 (idempotência de disparo por competência) | 🟢 |
| `_reversa_sdd/architecture.md#Modelo de Dados (ERD Embutido)` | Tabela `reminder_rules` possui `day_of_month`, sem coluna de horário | 🟢 |
| `_reversa_sdd/addenda/010-reenvio-retry-falhas.md#Impacto por artefato da extração` | Agendador em segundo plano executa ciclo periódico em memória | 🟢 |
| `_reversa_sdd/addenda/011-recebimento-por-competencia.md#Impacto por artefato da extração` | Processamento de regras pula clientes já marcados como recebidos ou em conferência na competência | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Contador / Operador | Definir o horário exato do dia em que os lembretes mensais devem começar a sair | Cria regra para o dia 05 às `09:00` para evitar envios de madrugada |
| Contador / Operador (Teste rápido) | Validar o disparo automático real em poucos minutos | Cria uma regra com o dia atual e horário 2 minutos à frente para observar o envio automático |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Toda regra automática passa a possuir um horário de envio no formato `HH:MM` (24 horas, de `00:00` a `23:59`). 🟢
   - Origem no legado: `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 4)
   - Tipo: alterada
2. **RN-02:** Regras já existentes antes desta atualização e novas regras criadas sem informar horário assumem o horário padrão `09:00` ou `00:00` — especificamente `00:00` para garantir retrocompatibilidade imediata no dia configurado sem bloquear regras antigas. 🟡
   - Origem no legado: `_reversa_sdd/domain.md#Glossário de Domínio`
   - Tipo: nova
3. **RN-03:** No processamento automático periódico, uma regra ativa só é elegível quando o dia do mês atual coincide com `day_of_month` **e** a hora:minuto atual (fuso local do servidor) é maior ou igual ao horário configurado na regra. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 4 e Regra 5)
   - Tipo: alterada
4. **RN-04:** A idempotência por `(regra, cliente, competência)` e a verificação de recebimento (`received` / `in_review`) permanecem inalteradas, garantindo que a regra dispare no máximo uma vez por cliente na competência mesmo após atingir o horário. 🟢
   - Origem no legado: `_reversa_sdd/addenda/011-recebimento-por-competencia.md#Impacto por artefato da extração`
   - Tipo: alterada
5. **RN-05:** O disparo manual sob demanda ("Processar Lembretes Agora") continua processando as regras do dia informado independentemente do horário configurado, permitindo execução imediata pelo operador quando desejado. 🟡
   - Origem no legado: `_reversa_sdd/architecture.md#Visão Geral Arquitetural`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | Persistir o horário de envio (`HH:MM`) nas regras automáticas, com padrão `00:00` para registros legados | Must | Campo armazenado para toda regra existente e nova no formato `HH:MM` válido (`00:00` a `23:59`) | 🟢 |
| RF-02 | Aceitar e validar o campo de horário na criação e listagem de regras via API | Must | Criação com horário válido retorna `201` com o horário salvo; formato inválido retorna `400`; listagem retorna o horário de cada regra | 🟢 |
| RF-03 | Exibir campo de horário no formulário "Nova Regra Recorrente" e coluna de horário na tabela "Regras cadastradas" da aba Automações | Must | Operador seleciona o horário (padrão `09:00` na interface ou valor escolhido) e visualiza `Dia DD às HH:MM` na listagem | 🟢 |
| RF-04 | Respeitar o horário configurado no disparo automático das regras, avaliando as regras a cada 60 segundos | Must | Regra configurada para `HH:MM` futuro no dia atual não envia antes de `HH:MM` e envia no primeiro ciclo a partir de `HH:MM` | 🟢 |
| RF-05 | Permitir que o disparo manual ("Processar Lembretes Agora") ignore a trava de horário quando acionado pelo operador | Should | Acionamento manual no dia da regra processa a regra mesmo antes do horário configurado | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Ciclo do agendador automático reduzido de 3600 segundos para 60 segundos, com consulta leve em memória/banco | Garante precisão de até 1 minuto no disparo no horário configurado sem sobrecarga perceptível | 🟢 |
| Segurança | Validação estrita do formato `HH:MM` (`^([01]\d|2[0-3]):[0-5]\d$`) na entrada da API | Evita valores inválidos ou corrupção de comparação temporal | 🟢 |
| Observabilidade | Manter registro normal de envios, falhas e idempotência por competência nos logs de disparo existentes | Preserva rastreabilidade e auditoria já existentes no histórico | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Criar regra com dia e horário válidos na aba Automações
  Dado que o operador está autenticado e acessa a aba Automações
  Quando preenche nome, template, dia "27", horário "18:08" e envia o formulário
  Então a regra é salva com dia 27 e horário "18:08"
  E aparece na listagem de regras cadastradas exibindo o horário "18:08"

Cenário: Rejeitar criação de regra com horário inválido
  Dado que uma requisição de criação de regra é enviada com horário "25:99"
  Quando a API valida os dados de entrada
  Então a operação é rejeitada com erro de validação (status 400)
  E nenhuma regra é criada

Cenário: Agendador automático respeita o horário configurado
  Dado que existe uma regra ativa para o dia 27 às "18:08" e um cliente ativo pendente
  Quando o processamento automático executa às "18:05" do dia 27
  Então nenhuma mensagem dessa regra é enviada
  Quando o processamento automático executa às "18:08" do dia 27
  Então a mensagem é enviada uma única vez para o cliente elegível

Cenário: Disparo manual ignora trava de horário
  Dado que existe uma regra ativa para o dia 27 às "23:00" e um cliente ativo pendente
  Quando o operador aciona "Processar Lembretes Agora" às "18:05" do dia 27
  Então a regra é processada imediatamente para o cliente elegível
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Sem persistência do horário não há agendamento por hora |
| RF-02 | Must | Contrato da API precisa receber, validar e devolver o horário |
| RF-03 | Must | Operador precisa configurar e visualizar o horário na aba Automações |
| RF-04 | Must | Núcleo da entrega: agendador precisa checar a cada 60s e respeitar `HH:MM` |
| RF-05 | Should | Mantém o botão manual útil para testes imediatos fora do horário |
| RNF de desempenho (60s) | Must | Sem ciclo de 60s, o horário configurado teria atraso de até 1 hora |

## 9. Esclarecimentos

> Nenhuma sessão de dúvidas registrada ainda. Rode `/reversa-clarify` quando houver `[DÚVIDA]` pendente.

## 10. Lacunas

Nenhuma lacuna aberta.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-requirements` | reversa |
