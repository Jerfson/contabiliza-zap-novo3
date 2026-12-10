# Requirements: Filtros Completos no Histórico de Envios

> Identificador: `007-filtros-historico`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Completar os filtros da aba Histórico de Envios para permitir filtrar disparos por cliente, competência (`YYYY-MM`) e período de datas (data inicial e final), além de categoria e status já existentes, corrigindo a aplicação dos filtros diretamente na consulta ao banco antes do limite de registros.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#4. Escopo (in)` | Painel/Dashboard e histórico de envios filtrável por cliente, categoria e período | 🟡 |
| `_reversa_sdd/sdd/reminder-dispatcher.md#6.1 Requisitos Principais` | RF-05: tela de Histórico filtrável por cliente, categoria e status com link `wa.me` | 🟡 |
| `_reversa_sdd/addenda/006-autenticacao-simples.md#Impacto por artefato da extração` | Rota `/api/logs` protegida por sessão autenticada | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Conferir rapidamente o histórico de cobranças de um cliente ou de um mês/período específico | Seleciona o cliente e a competência (ou intervalo de datas) na aba Histórico e visualiza apenas os disparos correspondentes |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Os filtros de consulta do histórico (`clientId`, `category`, `status`, `competence`, `from` e `to`) devem ser aplicados diretamente na consulta ao banco de dados **antes** da limitação de quantidade (`LIMIT`), evitando que registros antigos sejam ocultados quando houver mais de 100 envios na base. 🟡
   - Origem no legado: `_reversa_sdd/sdd/reminder-dispatcher.md#6.1`
   - Tipo: alterada
2. **RN-02:** Quando `from` e/ou `to` (formato `YYYY-MM-DD`) forem informados, a comparação deve considerar a data do envio (`sent_at`) de forma inclusiva do início do dia `from` até o fim do dia `to`. 🟡
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O endpoint de listagem de logs deve aceitar os parâmetros opcionais `clientId`, `category`, `status`, `competence` (`YYYY-MM`), `from` (`YYYY-MM-DD`) e `to` (`YYYY-MM-DD`), combinados com operador lógico E (`AND`). | Must | Dado base com mais de 100 registros, ao filtrar por `clientId` de um registro antigo, a API retorna o registro esperado. | 🟡 |
| RF-02 | A aba Histórico deve exibir um seletor de **Cliente** (com opção "Todos os clientes" e lista ordenada por nome), além dos filtros de Categoria e Status. | Must | Ao selecionar um cliente no dropdown, apenas os disparos daquele cliente são exibidos na tabela. | 🟡 |
| RF-03 | A aba Histórico deve permitir filtrar por **Competência** (`YYYY-MM`) e por **Período** (`De` / `Até`), além de oferecer um botão **Limpar filtros**. | Must | Ao preencher competência ou intervalo de datas e depois clicar em "Limpar filtros", todos os campos retornam ao padrão e a lista completa recarrega. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Segurança | Construção dinâmica de cláusulas `WHERE` usando exclusivamente prepared statements parametrizados | `_reversa_sdd/sdd/client-management.md#7` | 🟡 |
| Desempenho | Consulta filtrada de histórico executada em menos de 100 ms | `_reversa_sdd/sdd/reminder-dispatcher.md#7` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Filtro por cliente em base com mais de 100 registros (RF-01, RF-02)
  Dado que existem 120 registros no histórico e o registro mais antigo pertence ao cliente "Empresa Alfa"
  Quando o analista seleciona "Empresa Alfa" no filtro de cliente da aba Histórico
  Então a listagem exibe o registro da "Empresa Alfa" sem ser cortado pelo limite de 100 itens

Cenário: Filtro combinado por competência e período com limpeza de filtros (RF-03)
  Dado registros em competências diferentes no histórico
  Quando o analista filtra pela competência "2026-10" (ou período "2026-10-01" a "2026-10-31")
  Então apenas os disparos daquela competência/período são listados
  E ao clicar em "Limpar filtros", todos os filtros voltam ao estado vazio e os envios recentes são exibidos
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 (Filtros em SQL antes do LIMIT) | Must | Corrige bug de corte em bases > 100 logs e habilita novos filtros |
| RF-02 e RF-03 (UI de cliente, competência, período e limpar) | Must | Fecha 100% da entrega prevista no PRD e SDD |

## 9. Esclarecimentos

> Nenhuma sessão de dúvidas registrada ainda. Rode `/reversa-clarify` quando houver `[DÚVIDA]` pendente.

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
