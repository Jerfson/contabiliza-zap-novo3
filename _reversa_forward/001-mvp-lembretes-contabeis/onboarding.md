# Onboarding: Como rodar e testar o sistema

> Identificador: `001-mvp-lembretes-contabeis`

## Pré-requisitos
- Node.js 24+ instalado.

## Executar testes automatizados
```powershell
node --test tests/*.test.js
```

## Iniciar o sistema web
```powershell
node src/server.js
```
Acesse `http://localhost:3000` no navegador.

## Fluxo rápido de validação
1. Abra a aba **Clientes** e cadastre 1 ou 2 clientes com a tag `maquininha`.
2. Abra a aba **Templates** e confira os 3 modelos padrão (Maquininha, Imposto, Aviso).
3. Em **Automações**, crie uma regra para o dia atual (ou use "Processar Lembretes" informando o dia da regra).
4. Em **Aviso Avulso**, selecione um cliente, visualize o preview e envie.
5. Confira os registros e o botão **Abrir no WhatsApp** na aba **Histórico**.
