# Onboarding: 008-canal-email-smtp

> Passo a passo para testar a feature manualmente após a implementação.

1. Inicie o servidor (`npm start`) e faça login.
2. Acesse a aba **Configurações**.
3. Na seção **E-mail (SMTP)**, marque **Habilitar envio simultâneo por E-mail (SMTP)** e preencha host, porta, segurança, usuário, senha e remetente.
4. Clique em **Testar Conexão SMTP** para validar a comunicação com o servidor.
5. Salve as configurações e recarregue a página para confirmar que a senha aparece mascarada.
6. Dispare um aviso avulso para um cliente com e-mail cadastrado e outro sem e-mail; confira no **Histórico** os registros independentes de WhatsApp e `email_smtp`.
