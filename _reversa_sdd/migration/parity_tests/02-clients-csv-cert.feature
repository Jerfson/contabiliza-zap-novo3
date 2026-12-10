# spec-id: parity-02-clients-csv-cert
# origem: _reversa_sdd/clientes/requirements.md, _reversa_sdd/importacao-csv/requirements.md, _reversa_sdd/certificado-a1/requirements.md

@paridade @critico
Funcionalidade: Clientes, Importação CSV e Certificado A1

  Cenário: Normalização de WhatsApp e soft-delete com histórico
    Quando POST /api/clients recebe whatsapp "(11) 99999-0001"
    Então o cliente é salvo com whatsapp "5511999990001"
    E se o cliente possuir registros em dispatch_logs, DELETE /api/clients/:id inativa ao invés de excluir

  Cenário: Preview e commit transacional de CSV
    Dado um CSV separado por ";" com linhas válidas, duplicadas e inválidas
    Quando POST /api/clients/import/commit é executado
    Então apenas as linhas válidas são inseridas em transação única

  Cenário: Parsing em memória de Certificado A1
    Dado um arquivo .pfx ICP-Brasil válido em Base64 e senha correta
    Quando POST /api/clients/parse-certificate é executado
    Então retorna CNPJ/CPF formatado, empresa, e-mail e validade sem persistir arquivo ou senha
