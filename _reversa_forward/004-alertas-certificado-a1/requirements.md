# Requirements: Painel e Lembrete de Certificados A1 a Vencer

> Identificador: `004-alertas-certificado-a1`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Exibir no Dashboard os clientes ativos com Certificado Digital A1 vencido ou próximo do vencimento (ex.: nos próximos 30 dias), permitindo disparar um lembrete personalizado de renovação com um clique e registrar o envio no histórico.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/reminder-dispatcher.md#6.1` | Dashboard de resumo, disparo avulso e registro em histórico com link `wa.me` | 🟡 |
| `_reversa_sdd/sdd/template-engine.md#6.1` | Templates categorizados com variáveis `{{nome}}`, `{{empresa}}`, `{{vencimento}}` | 🟡 |
| `_reversa_forward/003-cadastro-certificado-a1/requirements.md#4` | Persistência de `document` (CNPJ/CPF) e `cert_valid_until` no cadastro de clientes | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Evitar que clientes fiquem com o certificado A1 vencido sem conseguir emitir notas ou declarações | Abre o Dashboard, vê a lista de certificados vencidos/a vencer e clica em "Avisar Renovação" para notificar o cliente |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Apenas clientes **ativos** com `cert_valid_until` preenchido devem ser avaliados para alertas de vencimento. 🟡
   - Origem no legado: `_reversa_sdd/sdd/client-management.md#3`
   - Tipo: nova
2. **RN-02:** Cada certificado avaliado é classificado como `vencido` (dias restantes < 0), `critico` (0 a 7 dias), `atencao` (8 a 30 dias) ou `em_dia` (> 30 dias). 🟡
   - Tipo: nova
3. **RN-03:** O disparo do lembrete de renovação deve usar a infraestrutura de envio e histórico existente, preenchendo `{{vencimento}}` com a data de validade do certificado. 🟡
   - Origem no legado: `_reversa_sdd/sdd/reminder-dispatcher.md#6.1`
   - Tipo: alterada

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve calcular e retornar no endpoint do Dashboard a contagem e a lista de clientes ativos com certificado vencido ou vencendo dentro da janela selecionada (15, 30 ou 60 dias; padrão 30), ordenados do mais urgente para o menos urgente. | Must | Dado 1 cliente vencido, 1 vencendo em 10 dias e 1 vencendo em 45 dias, com janela de 30 dias retorna os 2 primeiros; ao mudar para 60 dias, exibe os 3. | 🟡 |
| RF-02 | O Dashboard deve exibir um card resumo de "Certificados em Alerta" e uma seção/tabela com nome, empresa, CNPJ/CPF, data de validade, badge de urgência (`Vencido`, `Crítico`, `Atenção`) e botão "Avisar Renovação". | Must | Ao acessar o Dashboard com certificados em alerta, os badges correspondentes e o botão de ação são exibidos. | 🟡 |
| RF-03 | Ao clicar em "Avisar Renovação", o sistema deve disparar um aviso personalizado de renovação para o cliente (ou em lote para todos os listados) e registrar em `dispatch_logs` com link `wa.me`. | Must | Após clicar no botão, um novo registro aparece no Histórico com a data de vencimento do certificado interpolada. | 🟡 |
| RF-04 | O sistema deve incluir um template padrão de "Renovação de Certificado A1" caso ainda não exista na base. | Should | Ao iniciar o servidor com banco existente, o template de renovação está disponível sem duplicar os 3 iniciais. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Consulta e ordenação de alertas em menos de 100ms | `_reversa_sdd/sdd/client-management.md#7` | 🟡 |
| Confiabilidade | Datas inválidas ou vazias em `cert_valid_until` não devem quebrar o cálculo do Dashboard | `_reversa_sdd/sdd/reminder-dispatcher.md#11` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Exibição de certificados vencidos e a vencer no Dashboard
  Dado que existem clientes ativos com certificado vencido ontem e outro vencendo em 15 dias
  Quando o analista acessa o Dashboard
  Então o sistema exibe ambos na lista de alertas ordenados por urgência com badges "Vencido" e "Atenção"

Cenário: Envio de lembrete de renovação com 1 clique
  Dado um cliente na lista de alertas de certificado
  Quando o analista clica em "Avisar Renovação"
  Então o sistema envia e registra o lembrete no histórico contendo a data de vencimento do certificado
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 e RF-02 | Must | Visibilidade imediata de riscos de vencimento no Dashboard |
| RF-03 | Must | Ação direta de cobrança sem sair do painel |
| RF-04 | Should | Facilita uso imediato sem obrigar criação manual de template |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Como deve funcionar a janela de antecedência dos alertas de certificado no Dashboard?
  **R:** Seletor simples na tela (15, 30 ou 60 dias) com padrão inicial em 30 dias.

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento da janela de antecedência via `/reversa-clarify` | reversa |
