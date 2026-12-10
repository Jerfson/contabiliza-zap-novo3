# Evidencias de reproducao: BUG-20261209-EV90

## 1. Stack trace capturado em `desktop_error.log`

```text
Traceback (most recent call last):
  File "C:\Nova pasta\contabiliza-zap-novo2\app\desktop.py", line 179, in main
    runtime_mgr.start(db)
  File "C:\Nova pasta\contabiliza-zap-novo2\app\services\runtime_manager.py", line 376, in start
    raise TimeoutError(
TimeoutError: Evolution API v2 local nao respondeu em 127.0.0.1:8080 apos 90s.
```

## 2. Linha do tempo em `pgsql.log` (2026-12-09)

- `13:10:33.925`: PostgreSQL desligado ao fechar sessao anterior.
- `13:10:46.318`: PostgreSQL reiniciado em `127.0.0.1:5432`.
- `13:11:04.292`: Primeira conexao curta encerrada (18s apos inicio, etapa `prisma db push`).
- `13:11:05.181`: Segunda conexao curta encerrada (1s depois).
- `13:12:38.176`: Desligamento rapido acionado por `runtime_mgr.stop()` apos timeout de 90s no healthcheck HTTP da Evolution API v2.

## 3. Pontos de codigo envolvidos

- `app/desktop.py` (linhas 178-180): chamada sincrona `runtime_mgr.start(db)` antes de subir `uvicorn.Server` e `webview.create_window`.
- `app/services/runtime_manager.py` (linhas 218-260): `_start_postgres` verifica e encerra instancia orfa antes de subir.
- `app/services/runtime_manager.py` (linhas 305-380): `start` sobe `node.exe dist/main.js` sem verificacao previa de `node.exe` orfao e bloqueia no loop `_wait_for_http`.
