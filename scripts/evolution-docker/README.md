# Evolution API v2 no Docker Desktop (segundo plano)

## 1. Subir os containers no Docker Desktop

Abra o terminal na pasta `scripts/evolution-docker` e execute:

```powershell
docker compose up -d
```

Os containers `contabilizazap-evo-postgres` e `contabilizazap-evolution-api` iniciam automaticamente com `restart: unless-stopped` sempre que o Docker Desktop estiver rodando.

## 2. Configurar no ContabilizaZap

1. Abra o ContabilizaZap e vá em **Configurações**.
2. Em **Modo de execução da Evolution API**, selecione **Externa / Docker Desktop (não inicia runtime local)**.
3. Em **URL Base da Evolution API**, informe `http://127.0.0.1:8080`.
4. Em **API Key**, informe a mesma chave definida em `AUTHENTICATION_API_KEY` (padrão no `docker-compose.yml`: `contabilizazap_evo_key_troque_esta_chave`, recomendável alterar via `.env`).
5. Salve e clique em **Conectar WhatsApp (QR Code)**.

> Dica: caso configure webhook na Evolution API rodando em container Docker para chamar o ContabilizaZap rodando no Windows, use `http://host.docker.internal:3000/api/webhooks/evolution` (ajustando a porta se necessário).
