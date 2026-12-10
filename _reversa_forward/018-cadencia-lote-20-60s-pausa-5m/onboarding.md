# Onboarding: Testando a Cadência Anti-Banimento 20–60s + Pausa de 5 Minutos

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`

## Pré-requisitos

1. Provedor configurado como `evolution` (URL, instância e API Key válidas) na aba **Configurações**.
2. Pelo menos 2 clientes ativos (ou >20 clientes para validar a pausa de 5 minutos entre blocos).

## Passo a passo de validação manual

1. Acesse a aba **Aviso Avulso** no painel web.
2. Selecione uma tag ou clientes e escreva uma mensagem de teste.
3. Clique em **Enviar Aviso**.
4. Observe a barra de progresso:
   - Após o 1º envio, antes do 2º envio, o texto de fase exibe a contagem regressiva entre `20s` e `60s` (ex.: `Aguardando intervalo anti-banimento: 42s...`).
   - Ao completar 20 envios (com mais destinatários na fila), a fase muda para a pausa de 5 minutos com contagem regressiva a partir de `300s`.
5. Clique em **Cancelar Envio** durante uma contagem regressiva e confirme que o lote para imediatamente com status `cancelled`, mantendo os envios já realizados nos logs.
