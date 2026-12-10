# Requirements: Envio em Lote no Aviso Avulso com Fila e Proteção Anti-Banimento

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Esta funcionalidade transforma o disparo de Aviso Avulso em um processamento assíncrono em segundo plano com acompanhamento de progresso na interface, trava contra envio duplicado por clique repetido e pausa automática entre blocos de mensagens. O objetivo é permitir que o operador do escritório contábil envie comunicados para lotes maiores (como 60 ou mais clientes) sem travamento de requisição, sem duplicidade acidental e com menor risco de restrição ou banimento pelo WhatsApp.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|---|---|---|
| `_reversa_sdd/architecture.md#Visão Geral Arquitetural` | O sistema opera em camadas simples com interface web única, camada HTTP/API, serviços de domínio e persistência local | 🟢 |
| `_reversa_sdd/domain.md#Glossário de Domínio` | Define **Aviso Avulso** como disparo manual imediato para clientes selecionados ou filtrados por tag, registrando cada tentativa em `dispatch_logs` | 🟢 |
| `_reversa_sdd/disparador/requirements.md#RF-03` | Especifica `POST /api/dispatch/adhoc` para envio imediato a `client_ids`/`tag` com template ou corpo livre | 🟢 |
| `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega` | Registra pausa aleatória de `8.0` a `15.0` segundos entre envios consecutivos pela `evolution_api` em `send_adhoc`, mantendo o 1º envio imediato | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---|---|---|
| Operador / Contador do escritório | Enviar um comunicado avulso para toda a carteira ou um segmento grande (ex.: 60 clientes) | Seleciona os destinatários na aba Aviso Avulso, dispara o lote uma única vez, acompanha o progresso em tempo real e recebe confirmação clara de sucessos e falhas |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O disparo de Aviso Avulso pela `evolution_api` deve continuar aplicando o intervalo aleatório de `8.0` a `15.0` segundos entre mensagens consecutivas dentro de um mesmo bloco, mantendo o 1º envio imediato. 🟢
   - Origem no legado: `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega`
   - Tipo: alterada (estendida com pausa entre blocos e execução em segundo plano)
2. **RN-02:** Quando um lote avulso pela `evolution_api` ultrapassar o tamanho de um bloco (padrão `20` mensagens), o sistema deve aplicar uma pausa estendida aleatória entre blocos consecutivos (padrão `120` a `180` segundos), ambos configuráveis em Configurações, para reduzir a cadência contínua de disparos. 🟢
   - Origem no legado: `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega`
   - Tipo: nova
3. **RN-03:** Apenas um lote de Aviso Avulso pode estar em execução simultânea por vez no sistema; novas tentativas de disparo enquanto houver lote ativo devem ser rejeitadas com status `409`. 🟡
   - Origem no legado: `_reversa_sdd/disparador/design.md#Fluxos Alternativos`
   - Tipo: nova
4. **RN-04:** Quando todos os envios do lote falharem (`sent = 0` e `failed > 0`), a interface deve exibir alerta visual de erro em vez de mensagem de sucesso. 🟢
   - Origem no legado: `_reversa_sdd/disparador/requirements.md#RF-03`
   - Tipo: alterada

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|---|---|---|---|---|
| RF-01 | Iniciar envio avulso como tarefa em segundo plano quando solicitado pela interface | Must | `POST /api/dispatch/adhoc` aceita o pedido e retorna identificador do lote (`job_id`) com status inicial `running` e contadores (`total`, `processed`, `sent`, `failed`) em menos de 1 segundo | 🟡 |
| RF-02 | Consultar progresso do lote avulso em andamento ou concluído | Must | `GET /api/dispatch/adhoc/status` (ou por `job_id`) retorna estado atual (`idle`, `running`, `completed`, `failed`), progresso numérico, tempo estimado/estado de pausa e lista de `logs` já processados | 🟡 |
| RF-03 | Bloquear envio duplicado e exibir progresso na interface do Aviso Avulso | Must | Enquanto o lote estiver ativo, o botão **Disparar Agora** permanece desabilitado, a interface exibe barra/texto de progresso (`processados / total`) e impede novo envio simultâneo | 🟡 |
| RF-04 | Aplicar pausa estendida configurável entre blocos de mensagens na `evolution_api` | Must | A cada `N` mensagens enviadas em lote pela `evolution_api` (padrão `20`, configurável), o sistema pausa entre o mínimo e máximo configurados (padrão `120`–`180` segundos) antes de retomar o próximo bloco, sem afetar o provedor `whatsapp_local` | 🟢 |
| RF-05 | Exibir feedback fiel ao resultado do envio avulso na interface | Must | Ao concluir o lote, a interface exibe alerta de erro se `sent == 0` e `failed > 0`, alerta de aviso parcial se `sent > 0` e `failed > 0`, e sucesso apenas quando `failed == 0` | 🟢 |
| RF-06 | Permitir cancelamento seguro de um lote avulso em andamento | Must | `POST /api/dispatch/adhoc/cancel` interrompe o processamento após a mensagem atual em curso, preservando os `dispatch_logs` já gravados e marcando o lote como `cancelled`; botão **Cancelar Envio** visível na interface durante execução | 🟢 |
| RF-07 | Solicitar confirmação explícita antes de disparar para toda a base ativa | Must | Se nenhum checkbox de cliente estiver marcado e o campo `tag` estiver vazio, a interface solicita confirmação explícita indicando a quantidade de clientes ativos antes de enviar `POST /api/dispatch/adhoc` | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|---|---|---|---|
| Desempenho | A resposta inicial de disparo em lote não pode ultrapassar 2 segundos, independentemente do total de clientes | Evita timeout de navegador/webview em lotes de 60+ clientes (`60 * 15s ≈ 15 min`) | 🟢 |
| Confiabilidade | Falhas individuais de envio em um cliente não podem interromper o restante do lote | Cada cliente já possui tratamento isolado em `dispatch_single_message` | 🟢 |
| Concorrência | O controle de lote ativo deve impedir duas execuções paralelas na mesma instância do WhatsApp | Evita rajadas simultâneas que dobram o risco de banimento | 🟡 |
| Observabilidade | Cada mensagem enviada ou falhada no lote em segundo plano deve continuar sendo registrada em `dispatch_logs` imediatamente após a tentativa | Mantém histórico consistente mesmo em interrupções ou cancelamento | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Disparo de lote avulso de 60 clientes sem travar a requisição HTTP
  Dado que existem 60 clientes ativos e o provedor configurado é evolution_api
  Quando o operador envia o formulário de Aviso Avulso para os 60 clientes
  Então a API responde em menos de 2 segundos com status de execução em andamento e total igual a 60
  E o botão Disparar Agora fica desabilitado enquanto o progresso é atualizado na tela

Cenário: Pausa estendida entre blocos na Evolution API
  Dado um lote avulso de 60 clientes pela evolution_api com tamanho de bloco configurado
  Quando o envio atinge o limite do primeiro bloco
  Então o sistema aguarda a pausa estendida entre blocos antes de enviar a próxima mensagem
  E mantém o intervalo aleatório de 8 a 15 segundos entre mensagens dentro de cada bloco

Cenário: Bloqueio de disparo simultâneo (duplo clique ou segunda aba)
  Dado que já existe um lote avulso com status running
  Quando uma nova requisição POST /api/dispatch/adhoc é enviada
  Então a API rejeita a solicitação com status HTTP 409 e mensagem informando que há um envio em andamento

Cenário: Feedback fiel quando todos os envios do lote falham
  Dado um lote avulso onde todas as tentativas retornam falha do provedor (sent = 0, failed = 2)
  Quando o lote é concluído
  Então a interface exibe alerta visual de erro e lista os motivos de falha na tabela de resultado

Cenário: Cancelamento de lote avulso em andamento
  Dado um lote avulso de 60 clientes em execução com 15 mensagens já processadas
  Quando o operador aciona o cancelamento do lote
  Então o processamento é interrompido sem iniciar o 16º cliente
  E os 15 registros já gravados em dispatch_logs são preservados
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02, RF-03 | Must | Eliminam timeout HTTP e duplo clique em lotes de 60+ clientes |
| RF-04 | Must | Reduz risco de banimento em lotes contínuos acima de um bloco |
| RF-05 | Must | Impede que falhas de envio sejam mascaradas como sucesso na UI |
| RF-06, RF-07 | Must | Dá controle imediato de cancelamento e evita disparo acidental para toda a base |

## 9. Esclarecimentos

### Sessão 2026-12-10

- **Q:** Qual deve ser o tamanho padrão de cada bloco e a pausa estendida entre blocos na Evolution API?
  **R:** Bloco de 20 mensagens com pausa de 120 a 180 segundos, configurável em Configurações.
- **Q:** O botão de cancelamento de lote em andamento (`RF-06`) deve entrar já nesta entrega?
  **R:** Sim, incluir botão **Cancelar Envio** nesta entrega.
- **Q:** Quando o usuário clicar em **Disparar Agora** sem marcar nenhum cliente e sem preencher nenhuma tag, o que o sistema deve fazer?
  **R:** Pedir confirmação explícita na interface ("Enviar para todos os N clientes ativos?") antes de iniciar o lote.

## 10. Lacunas

- Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-12-10 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-12-10 | Dúvidas integradas via `/reversa-clarify` (bloco/pausa configuráveis, cancelamento incluso e confirmação para envio global) | reversa |
