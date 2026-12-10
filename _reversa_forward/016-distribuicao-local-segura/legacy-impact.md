# Legacy Impact: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `.gitignore`, `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `.gitignore` | Infraestrutura | `regra-nova` | LOW | Ignora `runtime/`, `dist/`, artefatos Nuitka e chave privada Ed25519 |
| `requirements.txt` | Dependências | `regra-nova` | LOW | Adiciona `pywebview`, `pystray`, `pillow` e `nuitka` |
| `app/core/db.py` | Camada de Persistência | `regra-alterada` | MEDIUM | Resolve diretório gravável em `%LOCALAPPDATA%\ContabilizaZap\data` no modo desktop/frozen |
| `app/services/crypto.py` | Segurança / Criptografia | `componente-novo` | HIGH | Cifragem/decifragem via Windows DPAPI (`dpapi:v1:`) |
| `app/services/licensing.py` | Licenciamento Offline | `componente-novo` | HIGH | Validação Ed25519 atrelada ao HWID da máquina (vitalícia e temporária) |
| `app/services/runtime_manager.py` | Runtime Local | `componente-novo` | HIGH | Gerencia PostgreSQL portátil + Evolution API v2 em `127.0.0.1` e provisiona chaves |
| `app/services/settings.py` | Configurações | `regra-alterada` | HIGH | Cifra segredos em repouso em `app_settings` mantendo compatibilidade com legado |
| `app/routers/licensing.py`, `app/core/deps.py`, `app/main.py` | Camada HTTP / API | `delta-de-contrato-externo` | HIGH | Expõe `/api/license/*`, guarda de licença e `PUBLIC_DIR` congelado |
| `public/index.html`, `public/app.js` | Camada de Apresentação | `regra-alterada` | MEDIUM | Tela de ativação de licença por HWID antes do login |
| `app/desktop.py` | Shell Desktop | `componente-novo` | HIGH | Janela PyWebView + bandeja `pystray` + orquestração do runtime local |
| `app/packaging/*` | Empacotamento | `componente-novo` | LOW | CLI keygen/emissão de licenças, scripts Nuitka/runtime e script Inno Setup |
| `tests_py/test_*.py` | Testes | `regra-nova` | LOW | Cobertura de DPAPI/caminhos, Ed25519/HWID e `LocalRuntimeManager` |

## Diff conceitual por componente

- **Persistência e Configurações (`app/core/db.py`, `app/services/settings.py`):** Segredos internos deixam de ficar em texto claro em `app_settings` e passam a usar prefixo `dpapi:v1:`; em modo desktop, os dados saem da pasta do executável e vão para `%LOCALAPPDATA%\ContabilizaZap\data`.
- **Camada HTTP e Apresentação (`app/main.py`, `app/core/deps.py`, `public/`):** Adiciona etapa de validação de licença offline antes do acesso às rotas protegidas quando em modo desktop/enforced.
- **Runtime Local e Shell (`app/services/runtime_manager.py`, `app/desktop.py`):** Encapsula a experiência desktop sem terminal, mantendo agendador e Evolution API v2 vivos na bandeja do sistema.

## Preservadas

- Regra 1 a 6 e 8 (`_reversa_sdd/domain.md`): normalização/unicidade de WhatsApp, inativação lógica com histórico, proteção de templates em uso, dias 1–28, idempotência por competência/A1 e canal SMTP secundário.
- Regra 7 (`_reversa_sdd/domain.md`): arquivos `.pfx`/`.p12` e senhas de Certificado A1 continuam processados exclusivamente em memória, sem persistência em disco.
- Regra 10 (`_reversa_sdd/domain.md`): autenticação administrativa única com cookie `HttpOnly` e rate limit.

## Modificadas

- Regra 9 (`_reversa_sdd/domain.md`): quando o runtime local empacotado está presente, a primeira inicialização provisiona automaticamente `provider_mode = "evolution"` em `127.0.0.1`, preservando o fallback para `LocalWhatsappProvider` se desativado/indisponível.
- Dívida Técnica 4 (`_reversa_sdd/architecture.md#Dívidas Técnicas Identificadas`): segredos em `app_settings` (`evolution_api_key`, `evolution_webhook_secret`, `smtp_password`) passam a ser cifrados em repouso via DPAPI.
