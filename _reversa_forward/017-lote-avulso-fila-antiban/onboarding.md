# Onboarding de Teste: Envio em Lote no Aviso Avulso

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`

## Passo a passo para testar

1. Inicie o servidor (`python app/main.py`) e acesse `http://127.0.0.1:3000`.
2. Na aba **Configurações**, confirme que o provedor está em **Evolution API** (ou **Local** para teste rápido sem rede) e ajuste **Tamanho do bloco** (padrão `20`) e **Pausa entre blocos** (padrão `120` a `180`s), salvando em seguida.
3. Na aba **Aviso Avulso**:
   - **Teste 1 (confirmação global):** Deixe todos os checkboxes desmarcados e a tag vazia, preencha a mensagem e clique em **Disparar Agora**. Confirme que o sistema solicita confirmação informando a quantidade de clientes ativos.
   - **Teste 2 (progresso e trava):** Confirme o envio. Verifique que o botão **Disparar Agora** fica desabilitado, o botão **Cancelar Envio** aparece e o painel de progresso atualiza `processados / total`.
   - **Teste 3 (cancelamento):** Clique em **Cancelar Envio** durante a execução e verifique que o lote para após a mensagem atual, preservando os logs já gravados em **Histórico**.
   - **Teste 4 (feedback de falha):** Com a Evolution API desconectada ou URL inválida, dispare para 1 cliente e confirme que o toast exibido é de **erro** (vermelho) e não de sucesso.
