# Requirements: MVP Lembretes Automáticos e Mensagens Personalizadas

> Identificador: `001-mvp-lembretes-contabeis`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Sistema web simples para escritórios de contabilidade gerenciarem clientes, criarem templates de mensagens personalizadas com variáveis dinâmicas, agendarem lembretes automáticos recorrentes (extratos de maquininha e impostos) e dispararem avisos avulsos com histórico centralizado de envios.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#4. Escopo (in)` | Cadastro de clientes, templates com variáveis, regras recorrentes, avisos avulsos e histórico | 🟡 |
| `_reversa_sdd/personas.md#Persona 1: Analista Contábil` | Rotina mensal de cobrança de documentos e impostos via WhatsApp/planilha | 🟡 |
| `_reversa_sdd/sdd/client-management.md#6. Requisitos Funcionais` | CRUD de clientes com normalização de WhatsApp, tags e status ativo/inativo | 🟡 |
| `_reversa_sdd/sdd/template-engine.md#6. Requisitos Funcionais` | Templates por categoria (`maquininha`, `imposto`, `aviso`) e interpolação `{{variavel}}` | 🟡 |
| `_reversa_sdd/sdd/reminder-dispatcher.md#6. Requisitos Funcionais` | Regras mensais idempotentes, disparo avulso com preview, provedor abstraído e histórico | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Reduzir trabalho manual e evitar esquecimentos nas cobranças mensais | Configura lembretes mensais de extrato/imposto e dispara avisos avulsos com 1 clique |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Apenas clientes com `active = true` são elegíveis para disparos automáticos recorrentes. 🟡
   - Origem no legado: `_reversa_sdd/sdd/client-management.md#6.1`
   - Tipo: nova
2. **RN-02:** O número de WhatsApp deve ser normalizado para dígitos com DDI `55` padrão e ser único entre clientes cadastrados. 🟡
   - Origem no legado: `_reversa_sdd/sdd/client-management.md#11`
   - Tipo: nova
3. **RN-03:** Regras recorrentes mensais aceitam `day_of_month` entre `1` e `28` e garantem idempotência por `(rule_id, client_id, competence)` para não duplicar envios no mesmo mês. 🟡
   - Origem no legado: `_reversa_sdd/sdd/reminder-dispatcher.md#6.1`
   - Tipo: nova
4. **RN-04:** Variáveis suportadas nos templates (`{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}`) têm substituição determinística; valores ausentes viram string vazia sem deixar placeholders crus. 🟡
   - Origem no legado: `_reversa_sdd/sdd/template-engine.md#6.3`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve permitir cadastrar, listar, filtrar (busca, status, tag), editar e inativar clientes com validação e normalização de WhatsApp. | Must | CRUD completo funcionando via API e UI web com bloqueio de WhatsApp duplicado (HTTP 409). | 🟡 |
| RF-02 | O sistema deve permitir criar, listar, editar e excluir templates categorizados (`maquininha`, `imposto`, `aviso`) com seed inicial de 3 modelos e preview em tempo real. | Must | Seed cria 3 templates no primeiro boot; preview interpola variáveis corretamente. | 🟡 |
| RF-03 | O sistema deve permitir criar, listar, ativar/pausar e excluir regras recorrentes mensais (dia 1..28, template e tag/todos). | Must | Regra salva persiste no SQLite e aparece na listagem de automações. | 🟡 |
| RF-04 | O sistema deve processar regras do dia (via agendador e acionamento manual no painel) com idempotência por competência `YYYY-MM`. | Must | Executar 2x na mesma competência gera envios apenas na 1ª execução. | 🟡 |
| RF-05 | O sistema deve permitir disparar avisos avulsos para clientes selecionados ou por tag, com pré-visualização antes do envio. | Must | Disparo avulso grava registros em `dispatch_logs` com mensagem renderizada. | 🟡 |
| RF-06 | O sistema deve exibir Dashboard de resumo e Histórico filtrável por cliente, categoria e status com link rápido `wa.me`. | Must | Histórico exibe registros filtrados e botão funcional `https://wa.me/...`. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Listagem e disparo local em lote de até 200 clientes em < 2s | `_reversa_sdd/sdd/reminder-dispatcher.md#7` | 🟡 |
| Segurança | Queries parametrizadas (prepared statements) e interpolação sem `eval` | `_reversa_sdd/sdd/client-management.md#7`, `template-engine.md#7` | 🟡 |
| Portabilidade | Execução local autocontida com SQLite sem serviços externos obrigatórios | `_reversa_sdd/prd.md#6. Restrições` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Disparo automático idempotente de extrato de maquininha
  Dado que existem clientes ativos com tag "maquininha" e uma regra ativa para o dia 05
  Quando o processador de lembretes é executado para o dia 05 da competência "2026-11" duas vezes
  Então a primeira execução registra os envios como "enviado" no histórico e a segunda execução gera 0 novos envios

Cenário: Bloqueio de WhatsApp duplicado no cadastro
  Dado que já existe um cliente cadastrado com WhatsApp "11999990000"
  Quando o analista tenta cadastrar outro cliente com "(11) 99999-0000"
  Então o sistema rejeita a operação com erro 409 e mensagem explicativa
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 a RF-06 | Must | Compõem o núcleo mínimo viável definido no PRD |
| RNF de Portabilidade e Segurança | Must | Garantem execução local simples e segura |

## 9. Esclarecimentos

> Nenhuma sessão de dúvidas registrada ainda. Rode `/reversa-clarify` quando houver `[DÚVIDA]` pendente.

## 10. Lacunas

- 🔴 [DÚVIDA] Autenticação de usuários no sistema: no MVP local sem login obrigatório ou com senha única simples? (Premissa adotada no modo expresso: sem login no MVP local).
- 🔴 [DÚVIDA] Provedor de WhatsApp futuro (Evolution API, Meta Cloud API ou Z-API) para substituição do provedor local + `wa.me`.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` (modo expresso) | reversa |
