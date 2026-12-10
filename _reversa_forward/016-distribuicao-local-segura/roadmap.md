# Roadmap: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`
> Requirements: `_reversa_forward/016-distribuicao-local-segura/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Empacotar o ContabilizaZap como aplicativo desktop nativo para Windows usando **PyWebView** (Edge WebView2) e **pystray** (bandeja do sistema) sobre o backend FastAPI existente, compilado em binário nativo com **Nuitka**. Um gerenciador de processos embutido (`runtime_manager`) inicializará silenciosamente em `127.0.0.1` um **PostgreSQL portátil** e a **Evolution API v2** sobre **Node.js portátil**, provisionando chaves aleatórias fortes na primeira execução e cifrando segredos no SQLite via **Windows DPAPI** (`CryptProtectData`). O controle comercial usará **licença offline assinada via Ed25519** atrelada ao **HWID** da máquina (suportando validade para testes de 3 meses ou vitalícia), distribuído em instalador único **Inno Setup**.

## 2. Princípios aplicados

> Nenhum arquivo `.reversa/principles.md` encontrado no projeto; aplicando boas práticas padrão do Reversa (preservação de compatibilidade web/testes, isolamento de segredos e não-regressão do legado).

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Compatibilidade com modo web/testes (`pytest`) | `create_app()` e caminhos de dados mantêm comportamento padrão via variáveis de ambiente quando fora do modo desktop empacotado. | respeita |
| Privacidade de Certificado A1 (`_reversa_sdd/domain.md` Regra 7) | Arquivos `.pfx`/`.p12` e senhas continuam processados apenas em memória; DPAPI cifra apenas credenciais internas do sistema. | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Janela desktop com **PyWebView** + **pystray** (minimiza para bandeja ao fechar) | Usa WebView2 nativo do Windows 10/11 (~0 MB extra), mantém agendador e webhooks ativos em segundo plano e encerra processos filhos apenas por ação explícita no menu da bandeja. | Electron (~150 MB extra), abrir navegador padrão (pouco profissional), matar processos ao fechar janela (quebra agendamentos). | 🟢 |
| D-02 | **Nuitka** (`--standalone --windows-console-mode=disable`) para compilar o backend Python | Converte Python para C nativo, protegendo propriedade intelectual contra desempacotamento trivial sem exigir Python na máquina do cliente. | PyInstaller puro (facilmente descompactável), distribuição em código `.py` aberto. | 🟢 |
| D-03 | **Evolution API v2** + **Node.js portátil** + **PostgreSQL portátil** gerenciados via `runtime_manager.py` em `127.0.0.1` | Evolution API v2 exige PostgreSQL/MySQL (sem suporte oficial a SQLite no Prisma); Postgres portátil evita Docker e garante integridade transacional da sessão WhatsApp. | Docker Desktop (alto suporte/WSL2), Evolution v1 (descontinuada), micro-serviço Baileys próprio (custo de manutenção de protocolo). | 🟢 |
| D-04 | Criptografia em repouso via **Windows DPAPI** (`ctypes` `CryptProtectData` / `CryptUnprotectData`) com prefixo `dpapi:v1:` | Nativo do Windows, zero dependências externas, vincula segredos ao usuário/máquina local e permite migração transparente de valores em texto claro. | Chave fixa no código-fonte (insegura), SQLCipher (complexidade de compilação no Windows). | 🟢 |
| D-05 | Licenciamento offline via assinatura assimétrica **Ed25519** (`cryptography`, já instalada) vinculada ao `MachineGuid` + hash de volume (HWID) | Suporta venda única vitalícia e licenças temporárias (ex.: 90 dias para testes) sem servidor online; o app embute apenas a chave pública. | Checagem online periódica (desnecessária para venda única), chave simétrica embutida (vulnerável a engenharia reversa). | 🟢 |
| D-06 | Dados persistentes em `%LOCALAPPDATA%\ContabilizaZap` no modo desktop (com fallback para `./data` em dev/testes) | Diretório `Program Files` é somente leitura no Windows; separar binários de dados garante funcionamento sem admin e preservação em atualizações. | Gravar na pasta de instalação (falha por permissão UAC e apaga dados ao atualizar). | 🟢 |
| D-07 | Instalador único Windows com **Inno Setup** | Padrão gratuito para uso comercial no Windows; cria atalhos, desinstalador e preserva `%LOCALAPPDATA%`. | NSIS, instaladores manuais `.bat`. | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente; todas as `[DÚVIDA]` foram resolvidas via `/reversa-clarify`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| Camada de Persistência | `_reversa_sdd/architecture.md#Camada de Persistência` (`app/core/db.py`) | regra-alterada | Resolvimento de diretório gravável em `%LOCALAPPDATA%\ContabilizaZap\data` no modo desktop e criação da tabela `app_license` / suporte a segredos cifrados. |
| Configurações e Segredos | `_reversa_sdd/architecture.md#Dívidas Técnicas Identificadas` (`app/services/settings.py`) | regra-alterada | Cifragem/decifragem automática de `evolution_api_key`, `evolution_webhook_secret`, `smtp_password` e credenciais internas via novo `app/services/crypto.py` (DPAPI). |
| Provedor WhatsApp | `_reversa_sdd/architecture.md#Integrações Externas` (`app/services/provider.py`) | regra-alterada | Priorização automática do runtime local em `127.0.0.1` quando presente, mantendo fallback para `LocalWhatsappProvider` quando indisponível/desativado. |
| Camada HTTP / API | `_reversa_sdd/architecture.md#Camada HTTP / API` (`app/main.py`) | contrato-novo | Inclusão de `app/routers/licensing.py` (`/api/license/*`), verificação de licença ativa no acesso às rotas protegidas e resolução de `PUBLIC_DIR` em executável congelado. |
| Shell Desktop e Runtime | n/a (`app/desktop.py`, `app/services/runtime_manager.py`, `app/services/licensing.py`) | componente-novo | Gerenciador de subprocessos locais (Postgres + Evolution v2 em `127.0.0.1`), janela PyWebView, ícone na bandeja `pystray` e validação de licença Ed25519/HWID. |
| Empacotamento e Instalador | n/a (`scripts/prepare_runtime.ps1`, `scripts/build_desktop.ps1`, `scripts/generate_license.py`, `installer/contabilizazap.iss`) | componente-novo | Scripts de preparação do runtime portátil, geração de chaves/licenças offline, compilação Nuitka e empacotamento Inno Setup. |

## 6. Delta no modelo de dados

- Resumo das mudanças: Inclusão de armazenamento de token de licença offline (`app_license` ou chave dedicada em `app_settings`), além de cifragem com prefixo `dpapi:v1:` para segredos existentes em `app_settings` (`evolution_api_key`, `evolution_webhook_secret`, `smtp_password` e `local_pg_password`).
- Detalhe completo em: `_reversa_forward/016-distribuicao-local-segura/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| API de Licenciamento Local (`/api/license/*`) | HTTP | `_reversa_forward/016-distribuicao-local-segura/interfaces/licensing-http.md` |

## 8. Plano de migração

1. Na inicialização do `open_database()`, valores já existentes em texto claro para `evolution_api_key`, `evolution_webhook_secret` e `smtp_password` em `app_settings` são detectados (ausência do prefixo `dpapi:v1:`) e migrados transparentemente para formato cifrado ao serem salvos ou na rotina de boot desktop.
2. Em instalações novas, `%LOCALAPPDATA%\ContabilizaZap` é criado automaticamente com `data/balcao.sqlite` e `pgsql_data/`, preservado entre atualizações do instalador Inno Setup.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Porta padrão (`3000`, `8080`, `5432`) já ocupada no PC do cliente | alto | médio | Verificar disponibilidade de porta na inicialização; permitir fallback para porta livre em `127.0.0.1` e exibir diagnóstico claro se falhar. |
| Falso positivo no Windows Defender / SmartScreen por falta de Code Signing inicial | médio | alto | Documentar instrução no onboarding para o cliente ("Mais informações -> Executar assim mesmo") e estruturar build limpo com metadados de versão no Nuitka/Inno Setup. |
| Corrupção de dados do Postgres portátil por queda brusca de energia | médio | baixo | Encerramento gracioso via `pg_ctl stop -m fast` ao sair pela bandeja; Postgres realiza crash-recovery automático no próximo boot. |
| Cópia da pasta instalada para outro computador | alto | médio | Validação de assinatura Ed25519 atrelada ao HWID da máquina e bloqueio imediato das rotas funcionais até ativação válida. |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `pytest -p no:cacheprovider -v` passando 100% (incluindo novos testes de DPAPI, HWID/Ed25519, resolução de caminhos e runtime manager)
- [ ] `regression-watch.md` gerado
- [ ] Smoke test de execução desktop (`python -m app.desktop`) abrindo PyWebView + bandeja + runtime local em `127.0.0.1`

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-30 | Versão inicial gerada por `/reversa-plan` | reversa |
