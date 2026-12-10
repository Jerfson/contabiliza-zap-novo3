# Onboarding: 009-auto-alertas-certificado-a1

> Passo a passo para testar a feature manualmente após a implementação.

1. Inicie o servidor (`npm start`) e faça login.
2. Cadastre um cliente ativo com `cert_valid_until` para daqui a 15 dias e outro com certificado já vencido.
3. Acesse a aba **Automações** e localize o card **Alertas Automáticos de Certificado A1**.
4. Marque **Ativar disparo automático de Certificado A1**, confira os marcos `30, 15, 7, 0` e clique em **Salvar Automação A1**.
5. Clique em **Executar Alertas A1 Agora** e confira que ambos os clientes recebem o alerta no **Histórico**.
6. Clique novamente em **Executar Alertas A1 Agora** e confirme que `0` novos envios duplicados são gerados (`skipped: 2`).
