# Actions: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`
> Roadmap: `_reversa_forward/016-distribuicao-local-segura/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 15 |
| Paralelizáveis (`[//]`) | 10 |
| Maior cadeia de dependência | 4 |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Atualizar `.gitignore` para ignorar `runtime/`, `dist/`, `build/`, artefatos Nuitka e chave privada de licenciamento | - | `[//]` | `.gitignore` | 🟢 | `[X]` |
| T002 | Adicionar `pywebview`, `pystray`, `pillow` e `nuitka` em `requirements.txt` | - | `[//]` | `requirements.txt` | 🟢 | `[X]` |
| T003 | Atualizar `app/core/db.py` para resolver diretório gravável (`CONTABILIZAZAP_DATA_DIR` / `%LOCALAPPDATA%\ContabilizaZap\data` no modo desktop) mantendo `./data` em dev/testes | - | `[//]` | `app/core/db.py` | 🟢 | `[X]` |

## Fase 2, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T004 | Criar `app/services/crypto.py` com cifragem/decifragem via Windows DPAPI (`dpapi:v1:`) e fallback seguro para ambientes de teste não-Windows | - | `[//]` | `app/services/crypto.py` | 🟢 | `[X]` |
| T005 | Criar `app/services/licensing.py` com leitura estável de HWID e validação offline Ed25519 (`CZ1.<payload>.<sig>`) para licenças vitalícias e com expiração | - | `[//]` | `app/services/licensing.py` | 🟢 | `[X]` |
| T006 | Criar `app/services/runtime_manager.py` para provisionar chaves fortes em `127.0.0.1` e gerenciar ciclo de vida de PostgreSQL portátil + Evolution API v2 (healthcheck 30s) | T003, T004 | - | `app/services/runtime_manager.py` | 🟢 | `[X]` |

## Fase 3, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T007 | Atualizar `app/services/settings.py` para cifrar/decifrar `evolution_api_key`, `evolution_webhook_secret`, `smtp_password` e `local_pg_password` via `crypto.py` | T004 | - | `app/services/settings.py` | 🟢 | `[X]` |
| T008 | Criar `app/routers/licensing.py` (`/api/license/status` e `/activate`) e integrar guarda de licença e `PUBLIC_DIR` congelado em `app/main.py` | T005 | - | `app/routers/licensing.py` | 🟢 | `[X]` |
| T009 | Atualizar `public/index.html` e `public/app.js` para exibir tela/modal de ativação com cópia de HWID quando a licença estiver ausente ou expirada | T008 | - | `public/app.js` | 🟢 | `[X]` |
| T010 | Criar `app/desktop.py` integrando `runtime_manager`, servidor Uvicorn em `127.0.0.1`, janela PyWebView e bandeja `pystray` (minimiza ao fechar; sair encerra processos filhos) | T006, T008 | - | `app/desktop.py` | 🟢 | `[X]` |

## Fase 4, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T011 | Criar testes em `tests_py/test_crypto_and_paths.py` cobrindo cifragem em repouso no SQLite, migração de texto claro e `CONTABILIZAZAP_DATA_DIR` | T003, T007 | `[//]` | `tests_py/test_crypto_and_paths.py` | 🟢 | `[X]` |
| T012 | Criar testes em `tests_py/test_licensing.py` cobrindo validação Ed25519, HWID divergente, expiração de teste (90 dias), vitalícia e `/api/license/*` | T005, T008 | `[//]` | `tests_py/test_licensing.py` | 🟢 | `[X]` |
| T013 | Criar testes em `tests_py/test_runtime_manager.py` cobrindo provisionamento automático de credenciais em `127.0.0.1` e encerramento com mocks | T006 | `[//]` | `tests_py/test_runtime_manager.py` | 🟢 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T014 | Criar CLI `app/packaging/generate_license.py` para gerar par de chaves Ed25519 e emitir licenças vitalícias ou temporárias por HWID | T005 | `[//]` | `app/packaging/generate_license.py` | 🟢 | `[X]` |
| T015 | Criar `app/packaging/prepare_runtime.ps1`, `app/packaging/build_desktop.ps1` (Nuitka) e `app/packaging/contabilizazap.iss` (Inno Setup) | T010 | `[//]` | `app/packaging/build_desktop.ps1` | 🟢 | `[X]` |

## Notas de execução

- Todas as 15 ações concluídas com sucesso; `pytest -p no:cacheprovider -v` passou 31/31 testes.

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-30 | Versão inicial gerada por `/reversa-to-do` | reversa |
| 2026-11-30 | Todas as 15 ações concluídas por `/reversa-coding` | reversa |
