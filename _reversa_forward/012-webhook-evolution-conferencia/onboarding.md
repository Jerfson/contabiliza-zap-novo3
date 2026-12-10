# Onboarding: Webhook Evolution API e Conferência de Recebimentos

> Identificador: `012-webhook-evolution-conferencia`
> Data: `2026-11-27`

## 1. Configuração na Evolution API (Docker Desktop)

1. Acesse **Configurações** no ContabilizaZap, defina um **Token secreto do Webhook** (ex.: `meu-segredo-local`) e salve.
2. Na sua instância da Evolution API (Docker Desktop), configure o webhook para:
   - **URL:** `http://host.docker.internal:3000/api/webhooks/evolution?secret=meu-segredo-local` (ou passe o header `x-webhook-secret: meu-segredo-local`).
   - **Eventos:** habilite `MESSAGES_UPSERT` (`messages.upsert`).

## 2. Passo a passo para testar

1. Envie um PDF ou foto do WhatsApp de um cliente cadastrado para o número conectado na Evolution API.
2. Abra a aba **Recebimentos** e confirme que o cliente aparece com status **Em conferência**.
3. Teste os dois fluxos:
   - **Aprovar:** muda para **Recebido**.
   - **Rejeitar e avisar:** volta para **Pendente** e envia a mensagem solicitando reenvio ao cliente.
