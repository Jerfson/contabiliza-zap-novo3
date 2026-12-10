# Spec: Motor de Templates Personalizados (template-engine)

> Selo 🟡 PLANEJADO em todos os itens.

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-11-23
**Reviewers:** N/A

---

## 1. Resumo

🟡 O componente `template-engine` permite criar, editar e gerenciar modelos de mensagens categorizados (Extrato de Maquininha, Impostos e Avisos Avulsos) com suporte a variáveis dinâmicas (`{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}`) e pré-visualização em tempo real antes do envio.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Redigir ou copiar/colar mensagens manualmente para cada cliente gera erros de digitação (nome errado, mês errado) e consome tempo significativo do analista.

**Evidências:**
🟡 Derivado de `prd.md`: as três demandas principais do escritório são cobrança de extratos de maquininha, lembretes de impostos e avisos avulsos, todas com estrutura repetitiva mas dados específicos por cliente.

**Por que agora:**
🟡 Templates reutilizáveis com interpolação segura são a base para automatizar lembretes recorrentes e agilizar avisos avulsos.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Disponibilizar templates iniciais prontos (seed) para Extrato de Maquininha, Impostos e Aviso Avulso.
- [ ] G-02: 🟡 Permitir criação e edição de templates com inserção rápida de variáveis suportadas.
- [ ] G-03: 🟡 Garantir renderização determinística com pré-visualização exata do texto final antes de qualquer disparo.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---|---|---|---|
| 🟡 Tempo para montar mensagem personalizada | 🟡 ~2 min por cliente | 🟡 <= 10 segundos | 🟡 90 dias |
| 🟡 Erros de variável não substituída em envios | 🟡 Não medido | 🟡 0% com fallback seguro | 🟡 90 dias |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 Geração de texto por inteligência artificial (LLM) dentro do editor de templates.
- NG-02: 🟡 Anexos binários (PDF, imagens) embutidos no template no MVP.
- NG-03: 🟡 Lógica condicional complexa (if/else/loops) na sintaxe de template; apenas substituição simples de placeholders `{{chave}}`.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 Analista Contábil.
**Usuário secundário:** 🟡 N/A no MVP.

**Jornada atual (sem a feature):**
1. 🟡 O analista mantém um bloco de notas com textos padrão.
2. 🟡 Copia o texto, troca manualmente o nome e o mês antes de enviar.

**Jornada futura (com a feature):**
1. 🟡 O analista cria ou escolhe um template da categoria desejada.
2. 🟡 O sistema preenche `{{nome}}`, `{{empresa}}`, `{{competencia}}` e `{{vencimento}}` automaticamente e mostra o preview.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | 🟡 O usuário deve poder criar, listar, editar e excluir templates informando título, categoria (`maquininha`, `imposto`, `aviso`), e corpo da mensagem. | Must | Dado título, categoria e corpo válidos, ao salvar, o template aparece listado na respectiva categoria. |
| RF-02 | 🟡 O sistema deve suportar interpolação das variáveis `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}` e `{{tipo}}` no corpo do template. | Must | Dado template `"Olá {{nome}}, envie o extrato de {{competencia}}"` e dados `{nome: "João", competencia: "11/2026"}`, a função retorna `"Olá João, envie o extrato de 11/2026"`. |
| RF-03 | 🟡 A UI deve oferecer botões de inserção rápida de variáveis e exibir uma pré-visualização em tempo real com dados de exemplo ou de um cliente selecionado. | Must | Ao clicar no chip `{{nome}}` ou digitar no editor, o texto e o preview são atualizados imediatamente. |
| RF-04 | 🟡 O sistema deve iniciar com pelo menos 3 templates padrão (seed) cobrindo Extrato de Maquininha, Impostos e Aviso Avulso. | Should | Na primeira inicialização com banco vazio, os 3 templates padrão estão disponíveis na listagem. |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário acessa a seção Templates e clica em "Novo Template".
2. 🟡 O usuário define título "Cobrança Extrato Stone/Cielo", seleciona categoria `maquininha` e digita o texto clicando nos atalhos `{{nome}}` e `{{competencia}}`.
3. 🟡 O sistema atualiza o painel de pré-visualização ao lado com um cliente de exemplo.
4. 🟡 O usuário clica em "Salvar" e o sistema persiste o template no SQLite.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Variável opcional ausente no cliente:**
1. 🟡 O template usa `{{empresa}}`, mas o cliente não possui empresa cadastrada.
2. 🟡 O motor de renderização substitui `{{empresa}}` por string vazia (ou fallback configurado) sem deixar `{{empresa}}` crua na mensagem final, normalizando espaços extras.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|---|---|---|---|
| RNF-01 | 🟡 Performance | 🟡 Renderização de 100 mensagens em < 50ms | 🟡 Interpolação pura em memória |
| RNF-02 | 🟡 Segurança | 🟡 Sem execução de código arbitrário (`eval`) na renderização | 🟡 Substituição literal via regex/mapa |
| RNF-03 | 🟡 Usabilidade | 🟡 Preview instantâneo (< 16ms) durante digitação | 🟡 Reatividade no frontend |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 Tela `/templates` (lista por categoria, editor de texto com chips clicáveis de variáveis, painel de preview) e endpoints `/api/templates`.

**Comportamento esperado:**
🟡 Cards ou tabela agrupados por categoria (`Extrato de Maquininha`, `Impostos`, `Avisos Avulsos`). No editor, clicar em uma variável insere o token na posição do cursor (ou ao final do texto).

**Estados da UI:**
- Estado vazio: 🟡 Mensagem orientando criar template (embora seed inicial já popule 3 modelos).
- Estado de carregamento: 🟡 Spinner/skeleton ao buscar templates.
- Estado de erro: 🟡 Alerta se título ou corpo estiverem vazios ao salvar.
- Estado de sucesso: 🟡 Confirmação visual ao salvar ou duplicar template.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
Template {
  id: integer (PK, autoincrement)
  title: string (obrigatório)
  category: enum('maquininha', 'imposto', 'aviso') (obrigatório)
  body: text (obrigatório)
  created_at: datetime
  updated_at: datetime
}
```

**Migrações necessárias:** 🟡 Sim — criação da tabela `templates` e seed inicial idempotente.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|---|---|---|
| 🟡 SQLite local | 🟡 Obrigatória | 🟡 Templates não são salvos nem carregados |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---|---|---|
| EC-01: Variável desconhecida no texto | 🟡 Usuário digita `{{cnpj}}` (não suportada) | 🟡 Sistema exibe aviso de variável não reconhecida no preview e mantém ou sinaliza antes de salvar |
| EC-02: Corpo do template vazio ou só espaços | 🟡 Usuário tenta salvar template sem texto | 🟡 Sistema rejeita com HTTP 400 e mensagem "O corpo da mensagem é obrigatório" |
| EC-03: Caracteres especiais/quebras de linha/emojis | 🟡 Template contém emojis e múltiplas linhas para WhatsApp | 🟡 Sistema preserva UTF-8, emojis e quebras de linha `\n` na persistência e renderização |
| EC-04: Indisponibilidade de persistência | 🟡 Falha ao gravar no SQLite | 🟡 API retorna HTTP 500 e UI mantém o texto no editor para não perder o trabalho do usuário |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 ⚠️ ABERTO: Mesma política local do MVP (`client-management`).
- **Autorização:** 🟡 Acesso completo ao usuário local do escritório.
- **Dados sensíveis:** 🟡 Templates não contêm dados pessoais fixos; apenas placeholders.
- **Auditoria:** 🟡 `created_at` e `updated_at` registrados.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 Entrega integrada no MVP com seed automático na primeira execução.
- **Como reverter (rollback):** 🟡 Reverter código e restaurar backup do banco.
- **Monitoramento pós-deploy:** 🟡 Validar que os 3 templates seed foram criados corretamente no primeiro boot.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---|---|---|---|
| OQ-01 | 🟡 Quais variáveis adicionais (ex.: `{{cnpj}}`, `{{valor}}`) serão mais úteis na versão 2? | 🟡 Baixo | 🟡 jerf-dev | 🟡 Pós-MVP |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---|---|---|
| 🟡 Usar sintaxe `{{variavel}}` com substituição por mapa fixo | 🟡 Engine completa como Handlebars/EJS | 🟡 Zero risco de injeção de código e compreensão imediata para usuários não-técnicos |

---

## Apêndice

### Referências
- `prd.md`, `personas.md`

### Histórico de Revisões
| Versão | Data | Autor | Mudanças |
|---|---|---|---|
| 1.0 | 2026-11-23 | reversa-spec-sdd | Criação inicial |


---

## Avaliação automática (spec_scorer.py)

```
SCORE TOTAL: 92.0/100  —  ⭐ Excelente — Pronta para implementação
Breakdown: Completude 90% (30%), Testabilidade 100% (25%), Clareza 75% (20%), Escopo 100% (15%), Edge Cases 100% (10%)
Melhorias recomendadas: Apenas 4 requisitos RF — recomendado mínimo 5; Possível contradição entre requisitos — revisar
Iterações: 1
```
