# Onboarding: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`

## Pré-requisitos de Desenvolvimento / Build

1. Instalar dependências Python atualizadas (`pip install -r requirements.txt`).
2. Para preparar o runtime local (`runtime/node`, `runtime/pgsql`, `runtime/evolution-api`), executar `powershell -ExecutionPolicy Bypass -File scripts/prepare_runtime.ps1`.
3. Gerar o par de chaves Ed25519 de licenciamento (uma única vez, guardando a chave privada fora do repositório) e emitir uma licença de teste ou vitalícia com `python scripts/generate_license.py`.

## Como testar localmente

1. **Testes automatizados:**
   ```bash
   pytest -p no:cacheprovider -v
   ```
2. **Modo Desktop (PyWebView + Bandeja + Runtime Local):**
   ```bash
   python -m app.desktop
   ```
   - Verificar que o PostgreSQL portátil e a Evolution API v2 sobem em `127.0.0.1`.
   - Verificar a tela de ativação caso não haja licença válida para o HWID local.
   - Após ativar, confirmar que fechar a janela no `X` minimiza para o ícone na bandeja do Windows e que **Sair completamente** encerra todos os processos filhos.

## Como gerar o instalador comercial

1. Compilar com Nuitka:
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/build_desktop.ps1
   ```
2. Compilar o script `installer/contabilizazap.iss` no **Inno Setup Compiler** para gerar `dist/ContabilizaZap_Setup.exe`.
