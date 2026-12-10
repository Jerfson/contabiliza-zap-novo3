# Cápsula de Reprodução (BUG-20261201-RP4M)

- **Ambiente:** Windows 11, Python 3.11/3.12 (`pythonw.exe -m app.desktop`)
- **Diretório de dados:** `C:\Users\jerfs\AppData\Local\ContabilizaZap\pgsql_data`
- **Comando com falha:** `pg_ctl.exe -D C:\Users\jerfs\AppData\Local\ContabilizaZap\pgsql_data -l ...\pgsql.log -o "-h 127.0.0.1 -p 51584" start`
- **Exit code:** `1`
- **Taxa:** determinístico sempre que `postgres.exe` já está ativo em `pgsql_data` (`1/1`)
- **Observação:** Log `Instância órfã do PostgreSQL detectada em C:\Users\jerfs\AppData\Local\ContabilizaZap\pgsql_data; encerrando antes de reiniciar.` registrado após a inclusão da checagem `pg_ctl status` em `_start_postgres`.
