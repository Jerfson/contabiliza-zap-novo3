# Requirements: Cadastro de Cliente via Certificado Digital A1

> Identificador: `003-cadastro-certificado-a1`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Permitir que o analista contábil cadastre um cliente enviando seu certificado digital A1 (`.pfx` ou `.p12`) e a respectiva senha, extraindo automaticamente nome/razão social, empresa, CPF/CNPJ, e-mail e data de validade para pré-preencher o cadastro sem digitação manual.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#4. Escopo (in)` | Cadastro de clientes com nome, empresa, WhatsApp, e-mail e tags | 🟡 |
| `_reversa_sdd/sdd/client-management.md#6.1` | Regras de cadastro, normalização de WhatsApp e bloqueio de duplicidade | 🟡 |
| `_reversa_sdd/personas.md#Persona 1: Analista Contábil` | Analista busca agilizar cadastro inicial evitando erros de digitação | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Cadastrar novos clientes sem errar razão social ou CNPJ | Seleciona o arquivo `.pfx`/`.p12` do cliente, informa a senha, confere os dados extraídos, informa o WhatsApp e salva |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** A leitura do certificado digital A1 deve ocorrer exclusivamente em memória; o arquivo `.pfx`/`.p12` e a senha devem ser descartados imediatamente após a extração dos metadados, sem gravação em disco ou banco. 🟡
   - Tipo: nova
2. **RN-02:** Quando o certificado for de pessoa jurídica (e-CNPJ) ou física (e-CPF) no padrão ICP-Brasil, o sistema deve extrair o nome/razão social, o documento (CNPJ/CPF) e a data de validade, salvando `document` e `cert_valid_until` no cadastro do cliente para exibição na listagem. 🟡
   - Tipo: nova
3. **RN-03:** O WhatsApp continua obrigatório para concluir o cadastro do cliente, respeitando a normalização e a verificação de duplicidade já existentes. 🟡
   - Origem no legado: `_reversa_sdd/sdd/client-management.md#6.1`
   - Tipo: alterada

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O usuário deve poder selecionar um arquivo `.pfx` ou `.p12` (até 1 MB) e digitar a senha na tela de Clientes (botão "Cadastrar via Certificado A1"). | Must | Ao enviar arquivo válido e senha correta, a API retorna HTTP 200 com os campos extraídos. | 🟡 |
| RF-02 | O sistema deve extrair automaticamente `nome/razão social`, `empresa`, `CPF/CNPJ`, `e-mail` (quando presente) e `data de validade` (`validTo`) do certificado. | Must | Dado um certificado e-CNPJ com `CN=EMPRESA TESTE LTDA:12345678000199`, o retorno contém empresa, CNPJ formatado e data de validade em formato ISO/BR. | 🟡 |
| RF-03 | A interface deve pré-preencher o modal de cadastro de cliente com os dados extraídos, destacando a validade do certificado e sugerindo a tag `certificado-a1`, permitindo ao usuário informar o WhatsApp e salvar. | Must | Após ler o certificado, o modal "Novo Cliente" abre com os campos preenchidos e permite salvar normalmente. | 🟡 |
| RF-04 | O sistema deve rejeitar senha incorreta, arquivo corrompido ou formato não suportado com mensagem clara sem expor detalhes internos nem salvar dados parciais. | Must | Ao enviar senha errada para um `.pfx` válido, a API retorna HTTP 400 com mensagem "Senha incorreta ou certificado inválido". | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Segurança | Processamento do arquivo `.pfx`/`.p12` e senha apenas em memória, sem gravação em disco ou logs | `_reversa_sdd/prd.md#6. Restrições` (proteção de dados sensíveis) | 🟡 |
| Desempenho | Leitura e extração de metadados do certificado em menos de 1 segundo | `_reversa_sdd/sdd/client-management.md#7` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Extração e pré-preenchimento com certificado A1 válido
  Dado um arquivo ".pfx" válido protegido por senha
  Quando o analista envia o arquivo e a senha correta na opção "Cadastrar via Certificado A1"
  Então o sistema extrai nome, empresa, CNPJ/CPF, e-mail (se houver) e validade
  E abre o formulário de cliente pré-preenchido pronto para informar o WhatsApp e salvar

Cenário: Senha incorreta no certificado A1
  Dado um arquivo ".pfx" válido
  Quando o analista informa uma senha incorreta
  Então o sistema retorna erro claro informando que a senha ou o arquivo é inválido
  E não cria nenhum registro no banco de dados
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 a RF-04 | Must | Entregam o fluxo completo de leitura segura e pré-preenchimento |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Os campos extraídos CNPJ/CPF e validade do certificado devem ser salvos no cadastro do cliente?
  **R:** Sim — salvar CNPJ/CPF e data de validade do certificado no banco e exibir na tabela de clientes.
- **Q:** O que o sistema deve fazer com o arquivo `.pfx`/`.p12` após ler os dados?
  **R:** Descartar imediatamente da memória após extrair os metadados, sem guardar arquivo nem senha no servidor.

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento das dúvidas 1 e 2 via `/reversa-clarify` | reversa |
