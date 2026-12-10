# Requirements: Autenticação Simples (Login e Senha)

> Identificador: `006-autenticacao-simples`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Proteger o acesso à aplicação web e às rotas administrativas de clientes, templates, automações, disparos e configurações por meio de autenticação com login e sessão, permitindo que o analista contábil utilize o sistema em rede local ou servidor sem expor dados sensíveis nem credenciais externas.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/prd.md#6. Restrições` | Compliance: uso restrito à comunicação operacional com clientes cadastrados; sem exposição pública de dados sensíveis | 🟡 |
| `_reversa_sdd/personas.md#Persona 1: Analista Contábil` | Analista opera dados de clientes e disparos operacionais do escritório | 🟡 |
| `_reversa_sdd/addenda/005-integracao-evolution-api.md#Impacto por artefato da extração` | Sistema passa a armazenar credenciais de provedor externo (URL, instância e chave de API) em configurações persistidas | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Acessar o painel do escritório de forma segura em rede local ou servidor | Abre o sistema, informa suas credenciais na tela de login e passa a operar clientes, lembretes e configurações normalmente |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Todas as operações de leitura e escrita de clientes, templates, regras, disparos, histórico e configurações devem exigir sessão autenticada válida, retornando erro de não autorizado (HTTP 401) quando acessadas sem sessão. 🟡
   - Tipo: nova
2. **RN-02:** Senhas armazenadas pelo sistema nunca devem ser gravadas em texto claro; devem usar derivação criptográfica com salt aleatório por registro e comparação em tempo constante. 🟡
   - Tipo: nova
3. **RN-03:** A sessão autenticada deve expirar automaticamente após período de inatividade ou prazo máximo configurado (padrão de 24 horas), exigindo novo login ao expirar, e poder ser encerrada manualmente via logout. 🟡
   - Tipo: nova
4. **RN-04:** O agendador periódico interno de regras recorrentes deve continuar executando normalmente em segundo plano independentemente de haver sessão de usuário aberta no navegador. 🟡
   - Tipo: nova
5. **RN-05:** O sistema opera com um único usuário e senha administrativos compartilhados pelo escritório; enquanto nenhuma credencial existir na base (primeiro acesso), todas as rotas protegidas permanecem bloqueadas e a interface exibe obrigatoriamente o fluxo de configuração inicial para criação da conta única. 🟢
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O sistema deve exibir uma tela de login quando o usuário não possuir sessão autenticada válida, ou a tela de configuração inicial obrigatória quando ainda não houver credencial cadastrada, bloqueando o acesso às abas internas até a autenticação. | Must | Ao acessar a aplicação sem sessão válida, apenas o formulário de login (ou setup inicial, se sem credencial) é exibido e chamadas às rotas protegidas retornam HTTP 401. | 🟢 |
| RF-02 | O sistema deve permitir cadastrar o usuário e senha únicos no primeiro acesso (setup inicial, senha com mínimo de 8 caracteres), iniciando automaticamente a sessão autenticada e bloqueando novas chamadas de setup após concluído. | Must | Com banco vazio, o envio de usuário e senha válidos cria a credencial única, retorna cookie HTTP-only e rejeita futuras tentativas de setup com HTTP 409. | 🟢 |
| RF-03 | O sistema deve validar usuário e senha informados no login, iniciar uma sessão autenticada (cookie HTTP-only) e redirecionar o usuário para o Dashboard. | Must | Ao enviar credenciais válidas, a resposta retorna HTTP 200 com cookie de sessão HTTP-only e o painel carrega os dados do Dashboard. | 🟡 |
| RF-04 | O sistema deve rejeitar credenciais inválidas com mensagem genérica sem revelar qual campo falhou e aplicar limite de tentativas consecutivas. | Must | Após 5 tentativas inválidas em 15 minutos, novas tentativas retornam HTTP 429 com tempo de espera informado. | 🟡 |
| RF-05 | O usuário deve poder encerrar sua sessão clicando em "Sair" no menu lateral, invalidando a sessão atual no servidor. | Must | Ao clicar em "Sair", a sessão é invalidada no servidor e o usuário volta imediatamente à tela de login; requisições seguintes com o cookie antigo retornam HTTP 401. | 🟡 |
| RF-06 | O usuário autenticado deve poder alterar sua senha atual na aba de Configurações informando a senha vigente e a nova senha (mínimo 8 caracteres). | Should | Ao informar senha atual correta e nova senha válida, a senha é atualizada; se a senha atual estiver incorreta, retorna HTTP 400. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Segurança | Cookie de sessão `HttpOnly`, `SameSite=Lax` e hash de senha com salt único | `_reversa_sdd/prd.md#6. Restrições` (proteção contra exposição de dados sensíveis) | 🟡 |
| Desempenho | Verificação de sessão em rotas protegidas em menos de 10 ms | Evitar degradação perceptível nas consultas do Dashboard e listagens | 🟡 |
| Portabilidade | Zero dependência de provedor de identidade externo; funcionamento 100% local | `_reversa_sdd/prd.md#6. Restrições` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Setup inicial obrigatório no primeiro acesso (RF-01, RF-02)
  Dado que o banco não possui nenhuma credencial cadastrada
  Quando o analista acessa a aplicação pela primeira vez e cadastra usuário e senha válidos (>= 8 caracteres)
  Então o sistema cria a credencial única, inicia sessão autenticada HTTP-only e rejeita futuras tentativas de setup com HTTP 409

Cenário: Bloqueio de acesso sem sessão autenticada (RF-01)
  Dado que o usuário não está autenticado e já existe credencial cadastrada
  Quando solicita a listagem de clientes ou acessa o painel web
  Então as rotas protegidas retornam HTTP 401 e a interface exibe a tela de login

Cenário: Login bem-sucedido e acesso ao Dashboard (RF-03)
  Dado que existem credenciais válidas configuradas
  Quando o analista informa usuário e senha corretos na tela de login
  Então o sistema cria uma sessão autenticada HTTP-only e exibe o Dashboard

Cenário: Bloqueio temporário por excesso de tentativas inválidas (RF-04)
  Dado um usuário tentando acessar o sistema
  Quando envia 5 senhas incorretas consecutivas dentro de 15 minutos
  Então o sistema bloqueia novas tentativas temporariamente retornando HTTP 429

Cenário: Encerramento de sessão via logout (RF-05)
  Dado um usuário autenticado no painel
  Quando clica em "Sair"
  Então a sessão é invalidada no servidor e a interface retorna para a tela de login

Cenário: Alteração de senha com validação da senha atual (RF-06)
  Dado um usuário autenticado na aba Configurações
  Quando informa a senha atual correta e uma nova senha com pelo menos 8 caracteres
  Então o sistema atualiza a senha e aceita a nova senha no próximo login
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01, RF-02 e RF-03 (Setup inicial, tela de login e sessão) | Must | Núcleo mínimo da proteção de acesso |
| RF-04 (Bloqueio por tentativas inválidas) | Must | Previne força bruta quando exposto em rede |
| RF-05 (Logout) | Must | Permite encerrar acesso em estações compartilhadas |
| RF-06 (Alteração de senha) | Should | Autonomia operacional sem editar banco manualmente |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Como deve funcionar o modelo de credenciais do sistema?
  **R:** Usuário e senha únicos compartilhados pelo escritório (login administrativo único).
- **Q:** No primeiro boot com banco vazio (nenhuma senha cadastrada ainda), qual deve ser o comportamento?
  **R:** Exibir tela de configuração inicial obrigatória para cadastrar usuário e senha no primeiro acesso.

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento de modelo de credenciais e setup inicial via `/reversa-clarify` | reversa |
