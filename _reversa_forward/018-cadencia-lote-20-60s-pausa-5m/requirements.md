# Requirements: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos a Cada 20 Envios

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

A feature implementa uma cadência fixa de proteção anti-banimento para envios em lote pela Evolution API no ContabilizaZap, inspirada no modelo do `contador-notifica`: antes de cada envio consecutivo, o sistema aguarda um intervalo aleatório uniforme entre 20 e 60 segundos e, a cada 20 mensagens enviadas com sucesso, executa uma pausa estendida de 5 minutos (300 segundos). O objetivo é reduzir o risco de bloqueio de instância WhatsApp sem exigir configuração manual complexa do operador.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|---|---|---|
| `_reversa_sdd/architecture.md#Camada de Serviços` | O módulo `dispatcher` orquestra envios em lote para clientes ativos e registra cada tentativa em `dispatch_logs`. | 🟢 |
| `_reversa_sdd/architecture.md#Integrações Externas` | A integração com a Evolution API v2 realiza disparos de texto via HTTP/JSON com fallback para `LocalWhatsappProvider`. | 🟢 |
| `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` | Regras de fallback automático para provedor local e preservação de idempotência/logs de disparo por cliente. | 🟢 |
| `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega` | Adendo vigente que introduziu `apply_evolution_batch_delay` com intervalo aleatório de 8 a 15 segundos entre envios consecutivos pela Evolution API. | 🟢 |
| `_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md#Resumo da entrega` | Adendo vigente que estruturou o `AdHocJobManager` assíncrono com trava `409`, polling de progresso e cancelamento cooperativo no Aviso Avulso. | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---|---|---|
| Operador / Contador | Enviar avisos ou lembretes para dezenas de clientes pelo WhatsApp sem sofrer bloqueio de número | Dispara um lote de 45 clientes pela Evolution API; o sistema aguarda 20–60s por mensagem e faz uma pausa de 5 minutos após o 20º e o 40º envio. |
| Operador / Contador | Acompanhar o andamento e interromper um lote longo se necessário | Visualiza o progresso do lote em execução e aciona o cancelamento sem esperar o término de toda a fila. |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Antes de cada envio pela Evolution API em um lote, o sistema deve aguardar um intervalo aleatório uniforme entre 20 e 60 segundos (inclusive). 🟢
   - Origem no legado: `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega`
   - Tipo: alterada
2. **RN-02:** A cada 20 mensagens enviadas no lote pela Evolution API, o sistema deve executar uma pausa estendida de 300 segundos (5 minutos) e reiniciar o contador do bloco para os próximos 20 envios. 🟢
   - Origem no legado: `_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md#Resumo da entrega`
   - Tipo: alterada
3. **RN-03:** O modo local de links (`whatsapp_local`) e execuções de teste com cliente simulado não devem sofrer esperas reais de 20–60 segundos nem pausas de 300 segundos. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas`
   - Tipo: mantida
4. **RN-04:** O cancelamento solicitado pelo operador durante o intervalo de espera (20–60s) ou durante a pausa de bloco (300s) deve interromper a espera imediatamente e finalizar o lote com status `cancelled`, preservando os envios já concluídos. 🟢
   - Origem no legado: `_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md#Resumo da entrega`
   - Tipo: mantida
5. **RN-05:** A cadência fixa de `20–60` segundos por mensagem e pausa de `300` segundos (5 minutos) a cada `20` envios pela Evolution API aplica-se a todos os envios em lote (Aviso Avulso, regras automáticas mensais e alertas de Certificado A1), substituindo o intervalo anterior de `8–15` segundos nessas rotinas. 🟢
   - Origem no legado: `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega`
   - Tipo: alterada

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|---|---|---|---|---|
| RF-01 | Aplicar espera aleatória uniforme entre 20 e 60 segundos por mensagem em envios pela Evolution API | Must | Em um lote pela Evolution API, cada espera por mensagem sorteia um valor inteiro ou contínuo entre 20s e 60s. | 🟢 |
| RF-02 | Aplicar pausa de 300 segundos (5 minutos) a cada 20 mensagens enviadas no lote pela Evolution API | Must | Após o 20º envio bem-sucedido (e novamente após o 40º, 60º, etc., se houver mais destinatários), o sistema aguarda 300s antes de retomar e zera o contador de bloco. | 🟢 |
| RF-03 | Interromper imediatamente esperas e pausas quando o operador cancelar o lote em andamento | Must | Ao acionar o cancelamento durante uma espera de 20–60s ou pausa de 300s, o lote encerra sem aguardar o restante do temporizador e sem enviar para os clientes pendentes. | 🟢 |
| RF-04 | Expor estado claro da fase atual e do progresso do lote no endpoint de status e na interface | Should | O status do lote informa quando está enviando, aguardando intervalo entre mensagens ou em pausa de bloco de 5 minutos, além de `sent`, `failed`, `processed` e `total`. | 🟡 |
| RF-05 | Exibir contagem regressiva segundo a segundo (em segundos restantes) na interface durante a espera de 20–60s e a pausa de 300s | Should | Durante `waiting_next_message` e `pausing_between_blocks`, o endpoint `/api/dispatch/adhoc/status` retorna `delay_remaining_seconds` (inteiro decrescente) e a interface exibe os segundos restantes em tempo real. | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|---|---|---|---|
| Desempenho | O temporizador de espera e pausa deve ser assíncrono e não bloquear outras requisições da aplicação | `_reversa_sdd/architecture.md#Visão Geral Arquitetural` | 🟢 |
| Confiabilidade | Apenas 1 lote avulso pode executar por vez; novas tentativas concorrentes devem retornar erro `409` | `_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md#Resumo da entrega` | 🟢 |
| Testabilidade | O provedor local e suítes automatizadas com cliente HTTP injetado não devem executar `sleep` real de 20–300s | `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega` | 🟢 |
| Observabilidade | O status em andamento deve refletir a transição entre envio, espera entre mensagens e pausa de 5 minutos | `_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md#Resumo da entrega` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Lote pela Evolution API com mais de 20 destinatários aplica espera de 20–60s e pausa de 300s
  Dado que o provedor ativo é a Evolution API
  E existem 25 clientes ativos selecionados para o envio em lote
  Quando o operador inicia o envio em lote
  Então o sistema aplica uma espera aleatória entre 20 e 60 segundos para as mensagens
  E após completar 20 envios aplica uma pausa de 300 segundos antes do 21º envio
  E ao final contabiliza os 25 processados no status do lote

Cenário: Cancelamento durante pausa de 300 segundos interrompe o lote imediatamente
  Dado que um lote pela Evolution API está na pausa de 300 segundos após o 20º envio
  Quando o operador solicita o cancelamento do lote
  Então a pausa é interrompida imediatamente
  E o lote passa para o status "cancelled" sem enviar para os destinatários restantes

Cenário: Tentativa de iniciar segundo lote simultâneo retorna conflito
  Dado que já existe um lote avulso em execução
  Quando o operador solicita o início de um novo lote
  Então o sistema rejeita a requisição com código HTTP 409
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|---|---|---|
| RF-01 | Must | Núcleo da proteção anti-banimento por intervalo humano entre envios. |
| RF-02 | Must | Pausa periódica de 5 minutos a cada 20 envios evita rajadas contínuas. |
| RF-03 | Must | Lotes com pausas de 5 minutos precisam de cancelamento responsivo. |
| RF-04 | Should | Transparência para o operador durante execuções longas. |
| RF-05 | Could | Refinamento visual sujeito à confirmação de escopo. |

## 9. Esclarecimentos

### Sessão 2026-12-10

- **Q:** Onde a nova cadência (20–60s por mensagem + pausa de 5 minutos a cada 20 envios pela Evolution API) deve ser aplicada?
  **R:** Em todos os envios em lote pela Evolution API (Aviso Avulso, regras automáticas e alertas de Certificado A1), considerando a base de ~60 clientes.
- **Q:** Como o andamento da espera deve aparecer na interface do Aviso Avulso?
  **R:** Exibir contagem regressiva segundo a segundo (ex.: "Aguardando 37s..." / "Pausa de bloco: 285s...").

## 10. Lacunas

Nenhuma lacuna em aberto.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|---|---|---|
| 2026-12-10 | Versão inicial gerada por `/reversa-requirements` | reversa |
