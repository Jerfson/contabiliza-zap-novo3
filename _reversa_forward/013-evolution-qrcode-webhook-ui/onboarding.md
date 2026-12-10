# Onboarding: Conexão QR Code e Webhook 1-Clique da Evolution API

> Identificador: `013-evolution-qrcode-webhook-ui`
> Data: `2026-11-27`

## 1. Passo a passo para conectar sem abrir o painel da Evolution

1. Suba o container da Evolution API no Docker Desktop.
2. Abra o ContabilizaZap e vá em **Configurações**.
3. Preencha **URL Base da Evolution API**, **Nome da Instância** e **API Key** (e opcionalmente o **Token secreto do Webhook**) e clique em **Salvar Configurações**.
4. Clique em **Conectar WhatsApp (QR Code)** — se a instância ainda não existir, ela será criada automaticamente e o QR Code aparecerá na tela para escanear com o celular.
5. Após conectar, confira a URL pré-preenchida em **URL do Webhook** (padrão `http://host.docker.internal:3000/api/webhooks/evolution`) e clique em **Ativar Webhook na Evolution**.
