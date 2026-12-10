# Onboarding: 006-autenticacao-simples

> Passo a passo para testar a feature manualmente após a implementação.

1. Inicie o servidor com `npm start` e acesse `http://localhost:3000`.
2. Como não há usuário cadastrado no banco, a tela **Configuração Inicial** será exibida.
3. Cadastre um usuário (ex.: `admin`) e uma senha com pelo menos 8 caracteres.
4. O sistema autenticará automaticamente e abrirá o Dashboard.
5. Teste o logout clicando em **Sair** no menu lateral e confirme que o acesso às abas é bloqueado até novo login.
6. Teste errar a senha 5 vezes seguidas para validar o bloqueio temporário (HTTP 429).
7. Faça login novamente, vá em **Configurações** e teste a alteração de senha.
