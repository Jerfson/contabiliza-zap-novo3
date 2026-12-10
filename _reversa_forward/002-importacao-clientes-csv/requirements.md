# Requirements: Importação de Clientes em Lote via CSV

> Identificador: `002-importacao-clientes-csv`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Permitir que o analista contábil importe dezenas ou centenas de clientes de uma só vez a partir de um arquivo CSV exportado de planilhas ou sistemas contábeis, visualizando uma pré-configuração dos dados válidos, duplicados e inválidos antes de confirmar a gravação no banco.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#4. Escopo (in)` | Cadastro e gestão de clientes com nome, empresa, WhatsApp, e-mail e tags | 🟡 |
| `_reversa_sdd/personas.md#Persona 1: Analista Contábil` | Analista lida com dezenas de clientes simultaneamente vindos de planilhas | 🟡 |
| `_reversa_sdd/sdd/client-management.md#6.1` | Regras de normalização de WhatsApp (DDI 55) e bloqueio de duplicidade | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Cadastrar toda a carteira de clientes rapidamente sem digitar um por um | Seleciona arquivo CSV exportado, confere a pré-visualização e importa os clientes válidos em 1 clique |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Toda linha importada deve passar pela mesma validação e normalização de WhatsApp (DDI `55` padrão, 10 a 15 dígitos) do cadastro individual. 🟡
   - Origem no legado: `_reversa_sdd/sdd/client-management.md#11`
   - Tipo: nova
2. **RN-02:** O sistema deve identificar e sinalizar na pré-visualização linhas com nome ausente, WhatsApp inválido ou WhatsApp duplicado (tanto dentro do próprio CSV quanto em relação à base já cadastrada). 🟡
   - Origem no legado: `_reversa_sdd/sdd/client-management.md#6.1`
   - Tipo: nova
3. **RN-03:** A confirmação da importação deve processar apenas as linhas válidas e não abortar o lote inteiro caso existam linhas inválidas ou duplicadas; linhas com WhatsApp já existente na base devem ser **ignoradas (puladas)** mantendo o cliente atual intacto. 🟡
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O usuário deve poder selecionar ou enviar um arquivo `.csv` (até 2 MB / 2.000 linhas) na tela de Clientes e baixar um modelo CSV de exemplo. | Must | Ao clicar em "Baixar modelo CSV", um arquivo válido com cabeçalhos `nome,empresa,whatsapp,email,tags` é baixado. | 🟡 |
| RF-02 | O sistema deve analisar o CSV e exibir uma pré-visualização tabular classificando cada linha como `válida`, `duplicada` ou `inválida` (com o motivo do erro), além dos totais por categoria. | Must | Dado CSV com 2 linhas válidas, 1 duplicada e 1 sem telefone, a pré-visualização mostra contadores `2 válidas, 1 duplicada, 1 inválida` antes de salvar. | 🟡 |
| RF-03 | O usuário deve poder confirmar a importação em lote, gravando os clientes válidos no banco e recebendo um resumo final com contagem de importados, ignorados e erros. | Must | Após confirmar, apenas os 2 clientes válidos são persistidos e aparecem na listagem de Clientes. | 🟡 |
| RF-04 | O sistema deve aceitar arquivos CSV separados por vírgula (`,`) ou ponto e vírgula (`;`), comuns em planilhas em português (Excel PT-BR). | Should | Dado CSV exportado com `;` como separador, o sistema interpreta todas as colunas corretamente. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Pré-visualização e importação de até 1.000 linhas em menos de 2 segundos | `_reversa_sdd/sdd/client-management.md#7` | 🟡 |
| Segurança | Limite de tamanho do arquivo (2 MB) e uso de queries parametrizadas na inserção em lote | `_reversa_sdd/sdd/client-management.md#7` | 🟡 |
| Usabilidade | Mensagem de erro por linha indicando exatamente qual coluna ou dado falhou | `_reversa_sdd/personas.md#Persona 1: Analista Contábil` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Importação de CSV misto com pré-visualização
  Dado que já existe um cliente com WhatsApp "5511999990000" na base
  Quando o analista envia um CSV contendo 2 clientes novos válidos, 1 cliente com WhatsApp "11999990000" e 1 linha sem nome
  Então a pré-visualização exibe 2 válidos, 1 duplicado e 1 inválido com o motivo em cada linha
  E ao confirmar a importação, os 2 clientes novos são cadastrados e os outros 2 são ignorados

Cenário: Arquivo CSV vazio ou sem colunas obrigatórias
  Dado um arquivo CSV apenas com cabeçalho ou sem as colunas "nome" e "whatsapp"
  Quando o analista solicita a pré-visualização
  Então o sistema rejeita o arquivo com mensagem clara informando as colunas obrigatórias
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 (Upload e modelo CSV) | Must | Ponto de entrada da feature |
| RF-02 (Pré-visualização classificada) | Must | Evita importação cega de dados quebrados |
| RF-03 (Persistência em lote com resumo) | Must | Entrega o valor principal da importação |
| RF-04 (Detecção de `;` e `,`) | Should | Planilhas brasileiras frequentemente usam `;` |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Quando uma linha do CSV tiver um número de WhatsApp que já existe no banco, o que o sistema deve fazer?
  **R:** Apenas ignorar (pular) a linha duplicada, mantendo o cliente atual intacto.

## 10. Lacunas

- 🔴 [DÚVIDA] Quais variações de cabeçalho de coluna devem ser aceitas automaticamente além de `nome,empresa,whatsapp,email,tags` (ex.: `telefone`, `celular`, `razao_social`)?

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento da dúvida 1 via `/reversa-clarify` | reversa |
