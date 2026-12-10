# Requirements: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Permitir que o ContabilizaZap seja comercializado e instalado integralmente no computador Windows do cliente final em formato de aplicativo desktop fechado, embarcando o serviço local da Evolution API v2 e seu banco de dados relacional sem exigir configurações manuais, Docker ou conhecimentos técnicos do usuário. A feature também introduz isolamento de rede local, proteção criptográfica de segredos em repouso e controle de licenciamento por máquina para viabilizar distribuição comercial segura.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/architecture.md#Visão Geral Arquitetural` | Aplicação monolítica servida via HTTP com interface web em `public/` e banco SQLite local. | 🟢 |
| `_reversa_sdd/architecture.md#Integrações Externas` | Integração com Evolution API v2 via HTTP/HTTPS JSON com header `apikey` e timeout de 10s. | 🟢 |
| `_reversa_sdd/architecture.md#Dívidas Técnicas Identificadas` | Segredos (`evolution_api_key` e `smtp_password`) armazenados sem criptografia em repouso em `app_settings`. | 🟡 |
| `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` | Regra 7 define que certificados `.pfx`/`.p12` e senhas são processados em memória sem persistência em disco; Regra 9 define fallback para `LocalWhatsappProvider`. | 🟢 |
| `_reversa_sdd/addenda/013-evolution-qrcode-webhook-ui.md#Resumo da entrega` | Fluxo completo de criação de instância, QR Code, desconexão e webhook `MESSAGES_UPSERT` em 1 clique na aba Configurações. | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Escritório Contábil (Cliente Final) | Instalar e usar o sistema completo no próprio computador sem depender de servidor externo ou TI | Executa o instalador único no Windows, abre o aplicativo pelo ícone na Área de Trabalho e conecta o WhatsApp via QR Code na primeira utilização. |
| Produtor / Vendedor do Software | Distribuir o sistema comercialmente protegendo a propriedade intelectual e evitando uso não autorizado | Gera o pacote compilado e o instalador para Windows, vinculando cada instalação a uma licença válida para aquela máquina. |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Todo serviço de rede local iniciado pela aplicação (servidor web/API interno, serviço local da Evolution API v2 e banco de dados relacional embarcado) deve escutar exclusivamente na interface de loopback local (`127.0.0.1`), sendo proibido expor portas na rede local (`0.0.0.0`). 🟢
   - Origem no legado: `_reversa_sdd/architecture.md#Visão Geral Arquitetural`
   - Tipo: nova
2. **RN-02:** Na primeira inicialização em ambiente limpo, o sistema deve gerar automaticamente credenciais aleatórias fortes (chave de API da Evolution API v2, segredo de webhook e credenciais do banco embarcado), armazenando-as cifradas em repouso e vinculando-as automaticamente nas configurações internas. 🟡
   - Origem no legado: `_reversa_sdd/architecture.md#Dívidas Técnicas Identificadas`
   - Tipo: alterada
3. **RN-03:** Segredos sensíveis internos persistidos localmente (`evolution_api_key`, `smtp_password`, segredo de webhook e tokens de licença) devem ser criptografados com chave vinculada ao sistema operacional e ao usuário local antes da gravação em disco; mantém-se inalterada a regra do legado de processar arquivos `.pfx`/`.p12` de Certificado A1 e suas senhas exclusivamente em memória, sem persistência em disco ou banco. 🟢
   - Origem no legado: `_reversa_sdd/architecture.md#Dívidas Técnicas Identificadas` e `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 7)
   - Tipo: alterada
4. **RN-04:** A aplicação deve validar uma licença offline assinada vinculada ao identificador único de hardware (HWID) da máquina, suportando tanto licenças vitalícias (valor único, sem recorrência) quanto licenças com data de expiração opcional (ex.: período de testes de 3 meses). 🟢
   - Origem no legado: n/a
   - Tipo: nova
   - Origem no legado: n/a
   - Tipo: nova
5. **RN-05:** Caso o módulo local da Evolution API v2 esteja presente no pacote instalado, a aplicação deve gerenciá-lo automaticamente como modo padrão, mantendo o fallback para o provedor local de links apenas quando o serviço estiver indisponível ou desativado pelo usuário. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 9)
   - Tipo: alterada
6. **RN-06:** Ao fechar a janela principal do aplicativo desktop, a interface deve minimizar para a bandeja do sistema mantendo o servidor interno, a Evolution API v2 e o banco embarcado ativos em segundo plano para agendamentos e webhooks; o encerramento completo dos serviços ocorre apenas por ação explícita no menu da bandeja. 🟢
   - Origem no legado: n/a
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | Abrir a interface do sistema em janela nativa de aplicativo desktop e minimizar para a bandeja do sistema ao fechar, com opção explícita de encerrar todos os serviços | Must | Ao clicar no atalho do aplicativo, a janela desktop abre em até 15 segundos; fechar a janela mantém os serviços ativos na bandeja e a ação de sair no menu da bandeja encerra todos os processos filhos. | 🟢 |
| RF-02 | Inicializar e encerrar automaticamente o banco de dados relacional embarcado e o serviço local da Evolution API v2 em segundo plano | Must | Ao iniciar o aplicativo em máquina limpa sem dependências globais instaladas, o banco embarcado e a Evolution API v2 respondem localmente em `127.0.0.1` e ficam prontos para conexão via QR Code. | 🟢 |
| RF-03 | Gerar automaticamente na primeira execução a chave de API local, o segredo de webhook e a configuração inicial de conexão entre o sistema e a Evolution API v2 local | Must | O usuário não precisa digitar URL da API ou Global API Key manualmente para conectar o WhatsApp na primeira vez; o QR Code é gerado ao clicar em conectar. | 🟢 |
| RF-04 | Criptografar em repouso todas as credenciais sensíveis armazenadas no banco SQLite local (`evolution_api_key`, `smtp_password`, segredo de webhook) | Must | Ao inspecionar diretamente o arquivo `balcao.sqlite`, nenhum segredo aparece em texto claro e a leitura do arquivo em outra máquina não revela os valores originais. | 🟡 |
| RF-05 | Exigir e validar licença offline assinada vinculada ao identificador de hardware da máquina na inicialização (suportando licença vitalícia ou com validade de teste) | Must | O sistema libera o uso apenas com chave de licença válida para o identificador da máquina atual (e dentro da validade, se definida); cópia da pasta instalada para outro computador resulta em bloqueio com tela de ativação. | 🟢 |
| RF-06 | Empacotar o código-fonte da aplicação em formato executável compilado e gerar um instalador único para Windows com atalhos e desinstalador | Must | O instalador conclui a instalação em máquina Windows limpa sem Python, Node.js ou banco de dados pré-instalados, criando atalho na Área de Trabalho e entrada de desinstalação no sistema. | 🟢 |
| RF-07 | Preservar dados da sessão do WhatsApp, banco de dados do aplicativo e configurações em diretório persistente do usuário durante atualizações ou reinstalações | Should | Ao reinstalar uma nova versão sobre uma instalação existente, os clientes cadastrados, histórico de disparos e sessão conectada do WhatsApp são mantidos. | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Segurança | Bind exclusivo em `127.0.0.1` para todas as portas internas (aplicação, Evolution API v2 e banco embarcado), bloqueando acesso externo pela rede local | Impede que terceiros na mesma rede Wi-Fi ou LAN interceptem sessões de WhatsApp ou disparem mensagens sem autorização. | 🟢 |
| Segurança | Proteção do código-fonte contra leitura direta ou desempacotamento trivial na máquina do cliente | Código compilado em binário nativo protege a propriedade intelectual para comercialização. | 🟢 |
| Segurança | Chaves aleatórias criptograficamente fortes (mínimo 32 caracteres) geradas por instalação para comunicação interna entre serviços | Elimina chaves padrão ou previsíveis compartilhadas entre diferentes clientes. | 🟢 |
| Confiabilidade | Verificação de saúde (*healthcheck*) dos serviços locais na inicialização com timeout máximo de 30 segundos e mensagem clara de diagnóstico em caso de falha de porta ocupada | Evita travamentos silenciosos caso outra aplicação já ocupe a porta padrão no computador do cliente. | 🟡 |
| Usabilidade | Fluxo de instalação assistido em no máximo 3 cliques pelo usuário final, sem prompts de linha de comando visíveis | Público-alvo contábil não possui perfil técnico para configurar variáveis de ambiente ou terminais. | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Inicialização bem-sucedida em máquina Windows limpa
  Dado que o usuário instalou o sistema pelo instalador único em um computador sem Python, Node.js ou PostgreSQL instalados
  Quando o usuário abre o aplicativo pelo atalho da Área de Trabalho
  Então o sistema sobe o banco embarcado, a Evolution API v2 local e o servidor interno em 127.0.0.1
  E exibe a janela desktop nativa pronta para login e conexão do WhatsApp via QR Code

Cenário: Bloqueio de acesso pela rede local
  Dado que o aplicativo e a Evolution API v2 local estão em execução no computador do cliente
  Quando outro dispositivo na mesma rede tenta acessar a porta da aplicação ou da Evolution API v2 pelo IP da rede local
  Então a conexão é recusada porque os serviços escutam apenas em 127.0.0.1

Cenário: Proteção contra cópia para outra máquina
  Dado que o sistema foi ativado e licenciado no computador A
  Quando a pasta instalada é copiada e executada no computador B
  Então o sistema detecta divergência no identificador de hardware
  E bloqueia o acesso exibindo a solicitação de ativação de licença

Cenário: Tentativa de leitura direta de segredos no banco local
  Dado que as credenciais da Evolution API v2 e SMTP foram salvas pelo sistema
  Quando alguém abre o arquivo SQLite local com um leitor de banco de dados externo
  Então os campos de segredos estão cifrados e ilegíveis em texto claro
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01, RF-02, RF-03 | Must | Essenciais para a experiência 100% local sem intervenção técnica do cliente. |
| RF-04, RF-05 | Must | Requisitos mínimos de segurança de dados e proteção comercial do software. |
| RF-06 | Must | Necessário para entrega em formato instalável comercial no Windows. |
| RF-07 | Should | Garante continuidade de dados em futuras atualizações sem perda de histórico. |
| RNF de Segurança (127.0.0.1 e código compilado) | Must | Pré-condição para distribuição segura em ambiente do cliente. |

## 9. Esclarecimentos

### Sessão 2026-11-30

- **Q:** Como deve funcionar a validação da licença vinculada ao identificador de hardware (HWID) da máquina?
  **R:** Venda por valor único (sem recorrência), com fase inicial de testes com amigos (~3 meses). Portanto, validação 100% offline por chave assinada vinculada ao HWID da máquina, com suporte opcional a data de expiração (para licenças de teste) ou licença vitalícia.
- **Q:** Como o sistema deve lidar com arquivos de Certificado Digital A1 (.pfx/.p12) e suas senhas?
  **R:** Manter a regra atual do legado: processar `.pfx`/`.p12` e senha apenas em memória sem salvar em disco, criptografando em repouso apenas as credenciais internas (`evolution_api_key`, `smtp_password` e segredo de webhook).
- **Q:** O que deve acontecer quando o usuário fechar a janela do aplicativo desktop?
  **R:** Minimizar para a bandeja do sistema (perto do relógio do Windows), mantendo backend, Evolution API v2 e banco embarcado rodando em segundo plano para agendamentos e webhooks, com opção explícita para sair completamente.

## 10. Lacunas

> Nenhuma lacuna pendente. Todas as dúvidas foram esclarecidas.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-30 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-30 | Esclarecida regra de licenciamento offline (venda única + suporte a validade de teste) via `/reversa-clarify` | reversa |
| 2026-11-30 | Esclarecidas persistência de Certificado A1 (apenas memória) e execução em bandeja do sistema via `/reversa-clarify` | reversa |
