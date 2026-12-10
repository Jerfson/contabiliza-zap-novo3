# Onboarding: Controle de Recebimento por Competência

> Identificador: `011-recebimento-por-competencia`
> Data: `2026-11-27`

## 1. Passo a passo para testar manualmente

1. Inicie o servidor (`python -m app.main`) e faça login.
2. Acesse a nova aba **Recebimentos**.
3. Selecione a competência atual (já vem preenchida por padrão).
4. Clique em **Marcar recebido** em um dos clientes ativos (opcionalmente informando uma observação).
5. Verifique que os contadores (**Recebidos** e **Pendentes**) atualizam na hora.
6. Vá em **Automações**, execute manualmente uma regra do dia para a mesma competência e confirme que o cliente marcado como recebido foi pulado (`skipped`) e não recebeu nova cobrança.
7. Volte em **Recebimentos** e teste **Desmarcar** para reverter o status para pendente.
