# Onboarding: 007-filtros-historico

> Passo a passo para testar a feature manualmente após a implementação.

1. Inicie o servidor (`npm start`) e faça login.
2. Dispare ao menos 2 avisos avulsos para clientes diferentes.
3. Acesse a aba **Histórico**.
4. Teste filtrar por **Cliente** no dropdown e confirme que apenas os disparos daquele cliente aparecem.
5. Teste filtrar por **Competência** (mês/ano) ou pelo intervalo **De / Até**.
6. Clique em **Limpar filtros** e confirme que todos os campos resetam e os disparos recentes reaparecem.
