# Investigation: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`

## 1. Análise do estado atual do código (`app/`)

- **Servidor HTTP (`app/main.py`):** Já utiliza `HOST = os.environ.get("HOST", "127.0.0.1")` e `PORT = int(os.environ.get("PORT", "3000"))`, servindo `PUBLIC_DIR` estaticamente e rodando `_scheduler_loop` a cada 60s.
- **Banco SQLite (`app/core/db.py`):** Atualmente usa `Path.cwd() / "data" / "balcao.sqlite"`. Em instalação desktop (`Program Files`), `Path.cwd()` pode não ter permissão de escrita, exigindo resolução para `%LOCALAPPDATA%\ContabilizaZap\data\balcao.sqlite` quando em modo desktop/frozen.
- **Configurações (`app/services/settings.py`):** `evolution_api_key`, `evolution_webhook_secret` e `smtp_password` são gravados em texto claro na tabela `app_settings`. A biblioteca `cryptography>=43.0.0` já faz parte de `requirements.txt`.
- **Provedor WhatsApp (`app/services/provider.py`):** Comunica-se com a Evolution API v2 via `httpx` usando `evolution_url`, `evolution_instance` e `evolution_api_key`.

## 2. Alternativas avaliadas

### Banco de dados da Evolution API v2
- **SQLite no Prisma da Evolution v2:** Descartado — a Evolution API v2 removeu suporte oficial a SQLite no Prisma ORM, suportando apenas PostgreSQL e MySQL devido a concorrência de múltiplas instâncias e locks.
- **PostgreSQL Portátil (`pgsql/bin/initdb.exe` + `pg_ctl.exe`):** Escolhido — roda em processo isolado no `127.0.0.1`, sem instalador Windows ou privilégios de administrador, mantendo compatibilidade integral com a Evolution API v2 oficial.

### Interface Desktop e Execução em Segundo Plano
- **PyWebView + pystray + Pillow:** Escolhido — utiliza o Microsoft Edge WebView2 nativo do Windows 10/11, mantendo o pacote leve e permitindo interceptar o evento `closing` para ocultar a janela na bandeja do sistema enquanto agendamentos e webhooks continuam ativos.
- **Electron / Tauri:** Descartados para manter a stack 100% Python integrada ao empacotamento Nuitka.

### Criptografia em Repouso e Licenciamento
- **Windows DPAPI (`ctypes.windll.crypt32.CryptProtectData`):** Escolhido — dispensa gerenciamento manual de chave mestra em disco; em sistemas não-Windows (ex.: testes em CI Linux), faz fallback controlado ou usa chave derivada apenas em ambiente de teste.
- **Ed25519 Offline (`cryptography.hazmat.primitives.asymmetric.ed25519`):** Escolhido — permite gerar chaves de licença assinadas pelo vendedor (vitalícia ou com `expires_at` para os 3 meses de teste) usando chave privada fora do código distribuído. O binário contém apenas a chave pública para verificação local contra o HWID.
