# PRD: balcão

> Selo 🟡 PLANEJADO. Documento gerado a partir de ideation + personas.

**Versão:** 1.0
**Data:** 2026-11-23T13:55:00-03:00
**Autor:** reversa-drafter
**Status:** rascunho

---

## 1. Problema

🟡 Escritórios de contabilidade perdem tempo cobrando manualmente clientes todo mês (extratos de maquininha, guias e vencimentos de impostos, além de avisos avulsos), gerando esquecimentos, atrasos fiscais e retrabalho no atendimento.

### Quem sente
🟡 **Analista Contábil**: sente o problema no início do mês e próximo aos vencimentos fiscais, ao lidar com dezenas de clientes simultaneamente via planilhas e WhatsApp Web.

---

## 2. Personas-alvo

🟡 Referência completa em [`personas.md`](./personas.md). Resumo:

- **Analista Contábil**: 🟡 Responsável pela rotina mensal de cobrança de documentos e comunicados; sofre com trabalho repetitivo manual e falta de histórico centralizado.

---

## 3. Métricas de sucesso

🟡 [INDEFINIDO, validar com usuário] — Sugestões iniciais para validação após o MVP:

| Métrica | Unidade | Alvo | Prazo |
|---|---|---|---|
| 🟡 Tempo gasto em cobranças mensais | 🟡 [INDEFINIDO] | 🟡 [INDEFINIDO] | 🟡 90 dias |
| 🟡 Taxa de clientes notificados no prazo | 🟡 % de clientes ativos | 🟡 [INDEFINIDO] | 🟡 90 dias |

---

## 4. Escopo (in)

🟡 Funcionalidades do MVP derivadas de `ideation.md` e `personas.md`:

- 🟡 Cadastro e gestão de clientes de contabilidade (nome, razão social/empresa, telefone/WhatsApp, e-mail, status ativo/inativo e categorias/tags como maquininha, Simples Nacional, etc.).
- 🟡 Gestão de templates de mensagens personalizadas com placeholders/variáveis (ex.: `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}`) para as categorias: Extrato de Maquininha, Impostos e Avisos Avulsos.
- 🟡 Agendamento e regras de lembretes automáticos recorrentes (mensais, por dia do mês, vinculando template + segmento/clientes).
- 🟡 Disparo de avisos avulsos personalizados para um cliente específico ou lote filtrado, com pré-visualização da mensagem renderizada antes do envio.
- 🟡 Motor de processamento/disparo de lembretes com provedor abstraído (no MVP, provedor local/simulado com log persistido e link rápido `wa.me` para envio assistido, pronto para plugar API externa).
- 🟡 Painel/Dashboard e histórico de envios (status: agendado, enviado, falhou; filtro por cliente, categoria e período).

---

## 5. Não-objetivos (out)

🟡 Itens explicitamente fora do escopo do MVP:

- 🟡 Integração direta com ERPs contábeis legados (Domínio, Alterdata, Questor, etc.).
- 🟡 Gateway de pagamento, emissão automática de boletos ou guias de impostos (DAS/DARF).
- 🟡 Chatbot com IA generativa ou atendimento bidirecional completo (inbox de respostas).
- 🟡 Multi-tenancy complexo com faturamento SaaS e gestão de assinaturas.

---

## 6. Restrições

🟡 Restrições técnicas, operacionais e de compliance para o MVP:

| Tipo | Descrição |
|---|---|
| 🟡 Técnica | 🟡 Aplicação web simples e autocontida, fácil de rodar localmente (Node.js/TypeScript ou Next.js + SQLite em arquivo local, sem necessidade de infraestrutura externa pesada). |
| 🟡 Prazo | 🟡 [INDEFINIDO, validar com usuário] — foco em MVP enxuto. |
| 🟡 Compliance | 🟡 Uso restrito à comunicação operacional com clientes cadastrados pelo escritório; sem exposição pública de dados sensíveis. |
| 🟡 Orçamento | 🟡 [INDEFINIDO, validar com usuário] — zero custo obrigatório de APIs pagas no MVP. |

---

## 7. Dependências externas

🟡 Dependências externas tratadas com abstração no MVP:

- 🟡 Canal de mensageria externo (WhatsApp API / E-mail SMTP): abstraído atrás de uma interface de envio; no MVP funciona com provedor local registrado em banco + geração de link `https://wa.me/...` para disparo imediato caso não haja API configurada.

---

## 8. Riscos

🟡 Riscos derivados das premissas e jornadas:

| Risco | Impacto | Probabilidade | Mitigação proposta |
|---|---|---|---|
| 🟡 Bloqueio ou falha ao plugar API não-oficial de WhatsApp | 🟡 Alto | 🟡 Média | 🟡 Abstrair provedor de envio e oferecer modo assistido (`wa.me`) + log local no MVP. |
| 🟡 Base de contatos/vencimentos desatualizada gerar envios errados | 🟡 Médio | 🟡 Média | 🟡 Exibir pré-visualização da mensagem renderizada e lista de destinatários antes de disparos em lote. |
| 🟡 Escopo crescer com integrações contábeis antes de validar o fluxo básico | 🟡 Alto | 🟡 Média | 🟡 Manter não-objetivos explícitos e focar no ciclo cadastro → template → lembrete → histórico. |

---

## 9. Critérios de aceite (alto nível)

🟡 Critérios principais para a persona Analista Contábil:

- 🟡 **Dado** que o analista cadastrou clientes e um template com `{{nome}}` e `{{competencia}}`, **Quando** ele cria um aviso avulso ou dispara um lembrete, **Então** o sistema renderiza a mensagem personalizada com os dados de cada cliente e registra o envio no histórico.
- 🟡 **Dado** que existe uma regra de lembrete automático mensal configurada para o dia X, **Quando** o processador de lembretes é executado naquela data (ou simulado manualmente no painel), **Então** os lembretes pendentes são gerados sem duplicidade para a mesma competência e registrados com status no histórico.
- 🟡 **Dado** que o analista acessa o histórico de envios, **Quando** filtra por cliente ou categoria (maquininha, impostos, aviso avulso), **Então** visualiza data/hora, mensagem enviada e status de cada disparo.

---

## Pendências de cobertura

🟡 Itens marcados `[INDEFINIDO]` que precisam de validação humana:
- Métricas de sucesso com alvo numérico e unidade definidos (Seção 3).
- Prazo e orçamento alvo do projeto (Seção 6).

---

Gerado por reversa-drafter em 2026-11-23T13:55:00-03:00
Fontes: ideation.md, personas.md
