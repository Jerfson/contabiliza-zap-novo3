# Spec: Gestão de Clientes (client-management)

> Selo 🟡 PLANEJADO em todos os itens.

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-11-23
**Reviewers:** N/A

---

## 1. Resumo

🟡 O componente `client-management` permite cadastrar, listar, filtrar, editar e inativar clientes do escritório de contabilidade, mantendo os dados de contato (WhatsApp e e-mail) e tags de perfil (ex.: maquininha, Simples Nacional) organizados para uso nos lembretes e avisos.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Hoje os dados dos clientes e suas obrigações (quem usa maquininha de cartão, qual regime tributário) ficam espalhados em planilhas ou na agenda do WhatsApp, causando esquecimentos na cobrança mensal.

**Evidências:**
🟡 Derivado de `prd.md` e `personas.md`: o Analista Contábil perde tempo procurando contatos e conferindo quem precisa receber cada tipo de lembrete.

**Por que agora:**
🟡 Sem uma base estruturada e filtrável de clientes, os componentes de template e disparo não conseguem segmentar destinatários nem personalizar mensagens.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Permitir o cadastro completo de um cliente em menos de 30 segundos com validação de contato.
- [ ] G-02: 🟡 Permitir filtragem instantânea por status (ativo/inativo), tag/segmento e busca textual (nome/empresa).
- [ ] G-03: 🟡 Garantir que apenas clientes ativos sejam incluídos em disparos automáticos recorrentes.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---|---|---|---|
| 🟡 Tempo médio de cadastro de cliente | 🟡 Planilha manual (~2 min) | 🟡 <= 30 segundos | 🟡 90 dias |
| 🟡 Taxa de clientes com telefone válido normalizado | 🟡 Não medido | 🟡 100% dos cadastros novos | 🟡 90 dias |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 Importação/sincronização automática com ERPs contábeis (Domínio, Alterdata, Questor).
- NG-02: 🟡 Portal de autoatendimento onde o próprio cliente edita seus dados cadastrais.
- NG-03: 🟡 Armazenamento de documentos fiscais anexos (PDFs de guias ou extratos) no cadastro do cliente.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 Analista Contábil (nível técnico intermediário, usa ferramentas web e WhatsApp Web no dia a dia).
**Usuário secundário:** 🟡 N/A no MVP.

**Jornada atual (sem a feature):**
1. 🟡 O analista abre uma planilha de clientes para conferir quem precisa enviar extrato de maquininha.
2. 🟡 Copia o número de telefone manualmente e cola no WhatsApp Web.

**Jornada futura (com a feature):**
1. 🟡 O analista cadastra o cliente uma única vez com WhatsApp e tags (ex.: `maquininha`, `simples-nacional`).
2. 🟡 Ao criar lembretes ou avisos, filtra os clientes pela tag em um clique.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | 🟡 O usuário deve poder cadastrar um cliente informando nome (obrigatório), empresa (opcional), WhatsApp (obrigatório, normalizado com DDI/DDD), e-mail (opcional) e tags (lista). | Must | Dado formulário preenchido com nome e WhatsApp válido, ao salvar, o cliente aparece na listagem e persiste no banco. |
| RF-02 | 🟡 O usuário deve poder listar clientes com busca por nome/empresa e filtros por status (`ativo`/`inativo`) e tag. | Must | Dado clientes cadastrados com tags distintas, ao filtrar por `maquininha`, apenas clientes com essa tag são exibidos. |
| RF-03 | 🟡 O usuário deve poder editar dados, tags e alternar o status (`ativo`/`inativo`) de qualquer cliente existente. | Must | Dado um cliente ativo, ao editá-lo para `inativo`, o status atualizado persiste e ele deixa de ser elegível para disparos automáticos. |
| RF-04 | 🟡 O sistema deve impedir o cadastro duplicado de clientes com o mesmo número de WhatsApp normalizado. | Should | Dado um cliente já cadastrado com `(11) 99999-0000`, ao tentar cadastrar outro com `11999990000`, o sistema retorna erro HTTP 409 e exibe aviso claro. |
| RF-05 | 🟡 O usuário deve poder excluir um cliente caso ele não possua histórico de envios ou inativá-lo caso possua. | Could | Dado cliente sem histórico, exclusão remove o registro; se houver histórico, o sistema sugere inativação para preservar auditoria. |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário acessa a tela de Clientes e clica em "Novo Cliente".
2. 🟡 O sistema exibe o formulário com campos Nome, Empresa, WhatsApp, E-mail, Tags e Status (padrão Ativo).
3. 🟡 O usuário preenche os dados, adiciona a tag `maquininha` e clica em "Salvar".
4. 🟡 O sistema valida e normaliza o telefone, persiste o registro no SQLite e exibe o cliente na tabela com feedback de sucesso.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Inativação de cliente:**
1. 🟡 Na listagem de clientes, o usuário clica em "Inativar" na linha do cliente.
2. 🟡 O sistema atualiza `active = false` e exibe badge "Inativo", removendo-o da elegibilidade de regras recorrentes.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|---|---|---|---|
| RNF-01 | 🟡 Performance | 🟡 Listagem e filtro < 200ms para até 1.000 clientes | 🟡 Consulta SQL indexada |
| RNF-02 | 🟡 Disponibilidade | 🟡 Operação local 100% offline-ready | 🟡 Sem dependência de rede externa para CRUD |
| RNF-03 | 🟡 Segurança | 🟡 Validação de entrada no backend contra SQL injection | 🟡 Prepared statements |
| RNF-04 | 🟡 Acessibilidade | 🟡 Formulários com labels associados e navegação por teclado | 🟡 Contraste adequado |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 Tela `/clients` (listagem, barra de busca/filtro por tag e status, modal/formulário de criação e edição) e endpoints `/api/clients`.

**Comportamento esperado:**
🟡 A tabela exibe Nome, Empresa, WhatsApp formatado, Tags em badges, Status e ações (Editar, Ativar/Inativar). A busca filtra dinamicamente sem recarregar a página.

**Estados da UI:**
- Estado vazio: 🟡 Mensagem "Nenhum cliente cadastrado ainda" com botão de destaque "Cadastrar primeiro cliente".
- Estado de carregamento: 🟡 Indicador visual durante requisição à API.
- Estado de erro: 🟡 Banner ou mensagem inline com o motivo da falha (ex.: WhatsApp inválido ou duplicado).
- Estado de sucesso: 🟡 Toast/notificação discreta confirmando criação ou atualização.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
Client {
  id: integer (PK, autoincrement)
  name: string (obrigatório)
  company: string (opcional)
  whatsapp: string (obrigatório, único normalizado apenas dígitos ex: 5511999990000)
  email: string (opcional)
  tags: string (JSON array de strings ou texto separado por vírgula)
  active: boolean (padrão true)
  created_at: datetime
  updated_at: datetime
}
```

**Migrações necessárias:** 🟡 Sim — criação inicial da tabela `clients` no SQLite.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|---|---|---|
| 🟡 SQLite local | 🟡 Obrigatória | 🟡 Sistema não persiste dados; exibe erro de inicialização |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---|---|---|
| EC-01: WhatsApp em formato variado | 🟡 Usuário digita `(11) 98765-4321` ou `+55 11 987654321` | 🟡 Sistema normaliza para dígitos (`5511987654321`) adicionando `55` se tiver 10-11 dígitos |
| EC-02: Telefone inválido | 🟡 Usuário informa menos de 10 dígitos ou letras | 🟡 Sistema rejeita com HTTP 400 e mensagem "Informe um WhatsApp válido com DDD" |
| EC-03: WhatsApp duplicado | 🟡 Cadastro com número já existente após normalização | 🟡 Sistema rejeita com HTTP 409 e mensagem "Já existe um cliente com este WhatsApp" |
| EC-04: Falha de escrita no banco | 🟡 Erro de disco ou permissão no SQLite | 🟡 API retorna HTTP 500 e UI exibe mensagem amigável sem perder os dados digitados no formulário |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 ⚠️ ABERTO: Acesso local sem login obrigatório no MVP (uso interno em estação do escritório).
- **Autorização:** 🟡 Todos os usuários locais têm acesso total ao CRUD de clientes.
- **Dados sensíveis:** 🟡 Telefone e e-mail armazenados apenas localmente em arquivo SQLite; não expostos em endpoints públicos.
- **Auditoria:** 🟡 Campos `created_at` e `updated_at` mantidos automaticamente.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 Entrega direta no MVP local (`balcão`).
- **Como reverter (rollback):** 🟡 Restaurar backup do arquivo SQLite ou reverter versão do repositório.
- **Monitoramento pós-deploy:** 🟡 Verificar logs do servidor Node e integridade dos cadastros iniciais.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---|---|---|---|
| OQ-01 | 🟡 Será necessário autenticar usuários com senha no MVP ou o sistema roda em rede interna confiável? | 🟡 Médio | 🟡 jerf-dev | 🟡 Pós-MVP |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---|---|---|
| 🟡 Normalizar WhatsApp para dígitos com DDI 55 padrão | 🟡 Guardar string livre | 🟡 Evita duplicidades e garante compatibilidade com links `wa.me` e futuras APIs |
| 🟡 Inativação lógica (`active = false`) em vez de exclusão forçada | 🟡 Exclusão física em cascata | 🟡 Preserva o histórico de envios já realizados para auditoria contábil |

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
SCORE TOTAL: 100.0/100  —  ⭐ Excelente — Pronta para implementação
Breakdown: Completude 100% (30%), Testabilidade 100% (25%), Clareza 100% (20%), Escopo 100% (15%), Edge Cases 100% (10%)
Iterações: 1
```
