# Onboarding de Teste: Horário nas Regras de Automação

> Identificador: `014-horario-regras-automacoes`
> Data: `2026-11-27`

## Passo a passo para testar rapidamente

1. Inicie o servidor normalmente (`python -m app.main`) — o agendador já sobe ativo (`enable_scheduler=True`) com ciclo de **60 segundos**.
2. Acesse `http://localhost:3000` e entre na aba **Automações**.
3. Em **Nova Regra Recorrente**, preencha:
   - **Nome da regra:** `Teste Horário`
   - **Template:** qualquer template desejado
   - **Dia do mês:** o dia de hoje (entre `1` e `28`)
   - **Horário:** 2 minutos à frente do horário atual (ex.: se agora são `18:12`, coloque `18:14`)
   - **Tag alvo:** deixe vazio (ou use a tag do cliente de teste)
4. Clique em **Criar Regra** e confirme que ela aparece em **Regras cadastradas** com o dia e o horário (`Dia DD às HH:MM`).
5. Aguarde o relógio atingir o horário configurado (até 60s de tolerância do ciclo):
   - Verifique na aba **Histórico de Envios** que o disparo foi registrado automaticamente para o cliente ativo pendente.
6. **Observação:** Se o cliente já estiver como `Recebido` ou `Em conferência` na competência atual na aba **Recebimentos**, ou já tiver recebido disparo desta mesma regra no mês, ele será pulado pela idempotência.
