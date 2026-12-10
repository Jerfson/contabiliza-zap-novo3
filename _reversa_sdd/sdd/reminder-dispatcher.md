# Spec: Agendador, Disparo e Histórico de Lembretes (reminder-dispatcher)

> Selo 🟡 PLANEJADO em todos os itens.

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-11-23
**Reviewers:** N/A

---

## 1. Resumo

🟡 O componente `reminder-dispatcher` gerencia regras de lembretes automáticos recorrentes (mensais por dia do mês), disparos de avisos avulsos em lote ou individuais, processamento idempotente da fila de envios por meio de um provedor abstraído (log local + link `wa.me` no MVP) e painel de histórico com filtros.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Mesmo tendo clientes e textos padrão, sem automação de recorrência e histórico centralizado o analista continua dependendo da própria memória para cobrar extratos todo início de mês ou avisar sobre impostos próximos do vencimento.

**Evidências:**
🟡 Derivado de `prd.md`: o núcleo do produto é automatizar lembretes recorrentes (maquininha, impostos), permitir avisos avulsos e registrar tudo em histórico consultável.

**Por que agora:**
🟡 Fecha o ciclo de valor do MVP, conectando clientes (`client-management`) e mensagens (`template-engine`) ao disparo e acompanhamento.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Permitir criar regras recorrentes mensais vinculando categoria, template, dia do mês e segmento de clientes (por tag ou todos ativos).
- [ ] G-02: 🟡 Garantir idempotência por competência (`YYYY-MM`), evitando que o mesmo cliente receba o mesmo lembrete automático duas vezes no mesmo mês.
- [ ] G-03: 🟡 Permitir envio imediato de avisos avulsos com pré-visualização antes da confirmação.
- [ ] G-04: 🟡 Registrar 100% dos disparos no histórico com status (`agendado`, `enviado`, `falhou`) e ação rápida de abertura no WhatsApp (`wa.me`).

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---|---|---|---|
| 🟡 Lembretes automáticos duplicados na mesma competência | 🟡 Ocasional (manual) | 🟡 0 duplicidades | 🟡 90 dias |
| 🟡 Cobertura de registro no histórico de envios | 🟡 0% centralizado | 🟡 100% dos disparos registrados | 🟡 90 dias |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 Integração obrigatória com API paga do WhatsApp Business no MVP (o provedor é abstraído para funcionar 100% localmente).
- NG-02: 🟡 Recebimento e leitura de respostas dos clientes dentro do sistema (inbox bidirecional).
- NG-03: 🟡 Retry distribuído com filas externas (Redis/RabbitMQ); processamento ocorre no próprio servidor Node.js.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 Analista Contábil.
**Usuário secundário:** 🟡 N/A no MVP.

**Jornada atual (sem a feature):**
1. 🟡 O analista anota na agenda quando cobrar cada imposto ou extrato.
2. 🟡 Envia um por um no WhatsApp e não tem painel consolidado do que já foi enviado.

**Jornada futura (com a feature):**
1. 🟡 O analista configura uma regra mensal (ex.: todo dia 05 enviar template de extrato para clientes com tag `maquininha`).
2. 🟡 No dia 05 (ou clicando em "Processar Lembretes Agora"), o sistema gera e envia/registra os disparos e exibe o histórico completo.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | 🟡 O usuário deve poder criar, listar, ativar/pausar e excluir regras de lembrete automático informando nome, template, dia do mês (1 a 28), categoria e filtro de destinatários (todos ativos ou por tag). | Must | Dado uma regra criada para o dia 5 com tag `maquininha`, ela aparece ativa na lista de automações. |
| RF-02 | 🟡 O sistema deve executar um processador de regras (agendado periodicamente e acionável manualmente via botão "Processar Hoje") que identifica regras do dia, resolve clientes ativos elegíveis, renderiza a mensagem e envia via provedor abstraído. | Must | Ao acionar o processador para uma data correspondente ao dia da regra, todos os clientes elegíveis recebem um registro de envio no histórico. |
| RF-03 | 🟡 O processador deve garantir idempotência por `(rule_id, client_id, competence)`, não gerando novo envio automático se já houver envio `enviado` para aquela competência. | Must | Ao rodar o processador duas vezes no mesmo dia/mês para a mesma regra, a segunda execução gera 0 novos envios. |
| RF-04 | 🟡 O usuário deve poder disparar um aviso avulso selecionando um template (ou texto livre), competência/vencimento e clientes específicos (ou tag), visualizando a prévia antes de confirmar o envio. | Must | Ao selecionar 2 clientes e confirmar o disparo avulso, 2 registros são gravados no histórico com as mensagens personalizadas. |
| RF-05 | 🟡 O sistema deve exibir um Dashboard resumo (total de clientes ativos, regras ativas, envios do mês) e uma tela de Histórico filtrável por cliente, categoria e status, incluindo botão "Abrir no WhatsApp" (`https://wa.me/<whatsapp>?text=<encoded>`). | Must | Ao acessar o Histórico e filtrar por `maquininha`, apenas envios dessa categoria são listados com link `wa.me` válido. |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário acessa Automações e cria uma regra "Extrato Maquininha" para o dia 05, vinculando o template de maquininha e a tag `maquininha`.
2. 🟡 Na data configurada (ou ao clicar em "Executar Processamento" no Dashboard/Automações), o sistema busca regras ativas para o dia.
3. 🟡 Para cada cliente ativo com a tag `maquininha` que ainda não recebeu na competência atual, o sistema renderiza a mensagem e aciona o provedor de envio.
4. 🟡 O provedor registra o envio com status `enviado` na tabela `dispatch_logs` e retorna sucesso.
5. 🟡 O usuário consulta o Histórico e vê todos os envios com data/hora, texto final e link `wa.me` caso deseje abrir diretamente no WhatsApp.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Disparo de Aviso Avulso:**
1. 🟡 O usuário acessa "Enviar Aviso", escolhe clientes ou tag, seleciona ou edita a mensagem com variáveis e clica em "Pré-visualizar".
2. 🟡 O sistema exibe a lista de destinatários e o texto renderizado do primeiro cliente.
3. 🟡 O usuário confirma e o sistema executa os disparos gravando cada um em `dispatch_logs`.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|---|---|---|---|
| RNF-01 | 🟡 Performance | 🟡 Processamento de 200 envios locais em < 2s | 🟡 Transação SQLite em lote |
| RNF-02 | 🟡 Confiabilidade | 🟡 Falha em 1 destinatário não aborta os demais do lote | 🟡 Isolamento por item com status `falhou` |
| RNF-03 | 🟡 Extensibilidade | 🟡 Interface `MessageProvider` desacoplada | 🟡 Permite plugar WhatsApp API/SMTP sem mudar regras de negócio |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 Telas `/` (Dashboard), `/automations` (regras recorrentes), `/send` (disparo avulso com preview), `/history` (log de envios) e endpoints `/api/rules`, `/api/dispatch`, `/api/logs`, `/api/dashboard`.

**Comportamento esperado:**
🟡 O Dashboard mostra cards de resumo, atalho para "Processar Lembretes de Hoje" (aceitando também simular uma data/dia para testes) e últimos envios.

**Estados da UI:**
- Estado vazio: 🟡 Orientação clara para criar a primeira regra ou enviar um aviso avulso.
- Estado de carregamento: 🟡 Botão desabilitado com texto "Processando..." durante disparo em lote.
- Estado de erro: 🟡 Exibe quantos envios falharam e o motivo no histórico.
- Estado de sucesso: 🟡 Resumo do lote: "X mensagens enviadas, Y ignoradas (já enviadas na competência)".

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
ReminderRule {
  id: integer (PK, autoincrement)
  name: string (obrigatório)
  template_id: integer (FK -> Template.id)
  category: enum('maquininha', 'imposto', 'aviso')
  day_of_month: integer (1..28)
  target_tag: string (opcional; vazio = todos ativos)
  active: boolean (padrão true)
  created_at: datetime
}

DispatchLog {
  id: integer (PK, autoincrement)
  rule_id: integer (nullable, FK -> ReminderRule.id)
  client_id: integer (FK -> Client.id)
  template_id: integer (nullable, FK -> Template.id)
  category: enum('maquininha', 'imposto', 'aviso')
  competence: string (ex: '2026-11')
  rendered_message: text
  channel: string (padrão 'whatsapp_local')
  status: enum('agendado', 'enviado', 'falhou')
  error_message: string (nullable)
  sent_at: datetime
}
```

**Migrações necessárias:** 🟡 Sim — criação das tabelas `reminder_rules` e `dispatch_logs` com índice único/consulta para idempotência.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|---|---|---|
| 🟡 `client-management` (clientes) | 🟡 Obrigatória | 🟡 Sem destinatários elegíveis |
| 🟡 `template-engine` (renderização) | 🟡 Obrigatória | 🟡 Sem interpolação de variáveis |
| 🟡 Provedor externo WhatsApp API (futuro) | 🟡 Opcional | 🟡 Fallback automático para provedor local + link `wa.me` |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---|---|---|
| EC-01: Execução dupla no mesmo mês | 🟡 Usuário clica duas vezes em "Processar" ou cron roda novamente | 🟡 Sistema verifica `dispatch_logs` por `(rule_id, client_id, competence)` e ignora quem já foi `enviado` |
| EC-02: Nenhum cliente ativo elegível | 🟡 Regra aponta para tag sem clientes ativos | 🟡 Processador conclui sem erro, retornando `0 enviados` |
| EC-03: Falha simulada ou erro no provedor | 🟡 Provedor externo retorna timeout ou erro | 🟡 Item é gravado como `falhou` com `error_message`, e o lote continua para os próximos clientes |
| EC-04: Dia do mês inválido | 🟡 Usuário tenta configurar dia 31 (que não existe em fevereiro) | 🟡 Sistema restringe o campo `day_of_month` entre `1` e `28` (HTTP 400 fora da faixa) |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 ⚠️ ABERTO: Mesma política local do MVP.
- **Autorização:** 🟡 Usuário local pode criar regras e disparar mensagens.
- **Dados sensíveis:** 🟡 Mensagens renderizadas ficam armazenadas apenas localmente em `dispatch_logs`.
- **Auditoria:** 🟡 Todo disparo gera registro imutável em `dispatch_logs` com timestamp `sent_at`.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 Entrega integrada no MVP com provedor local habilitado por padrão.
- **Como reverter (rollback):** 🟡 Desativar regras na UI (`active = false`) ou parar o servidor.
- **Monitoramento pós-deploy:** 🟡 Acompanhar contagem de `enviado` vs `falhou` na tela de Histórico.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---|---|---|---|
| OQ-01 | 🟡 Qual provedor de WhatsApp (Evolution API, Meta Cloud API, Z-API) será plugado após validação do MVP? | 🟡 Médio | 🟡 jerf-dev | 🟡 Pós-MVP |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---|---|---|
| 🟡 Restringir `day_of_month` de 1 a 28 | 🟡 Permitir 1 a 31 com ajuste de fim de mês | 🟡 Garante execução previsível em todos os meses do ano, inclusive fevereiro |
| 🟡 Abstrair `MessageProvider` com implementação local + link `wa.me` | 🟡 Exigir credenciais de API externa desde o dia 1 | 🟡 Permite testar e usar o sistema imediatamente sem custo ou risco de bloqueio |

---

## Apêndice

### Referências
- `prd.md`, `personas.md`, `client-management.md`, `template-engine.md`

### Histórico de Revisões
| Versão | Data | Autor | Mudanças |
|---|---|---|---|
| 1.0 | 2026-11-23 | reversa-spec-sdd | Criação inicial |


---

## Avaliação automática (spec_scorer.py)

```
SCORE TOTAL: 100.0/100  —  ⭐ Excelente — Pronta para implementação
Breakdown: Completude 100% (30%), Testabilidade 100% (25%), Clareza 100% (20%), Escopo 100% (15%), Edge Cases 100% (10%)
Iterações: 1
```
