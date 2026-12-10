# Certificado A1

> Especificação funcional da unit `certificado-a1` extraída de `src/services/certificate.js` e `src/server.js`.

## Visão Geral
Extrai em memória os metadados do titular (nome, empresa, CNPJ/CPF, e-mail e data de validade) a partir de um arquivo de Certificado Digital A1 (`.pfx`/`.p12`) enviado em Base64, agilizando o cadastro de clientes e o monitoramento de vencimentos.

## Responsabilidades
- Validar tamanho e formato Base64 do arquivo `.pfx`/`.p12`.
- Descriptografar o container PKCS#12 em memória usando a senha informada sem persistir arquivo nem senha.
- Selecionar o certificado folha (não-CA) na cadeia X.509.
- Extrair nome, organização (`O`), documento ICP-Brasil (`CNPJ` ou `CPF`), e-mail e validade (`certValidUntil`, `expired`).

## Regras de Negócio
- Limite máximo do arquivo: `1 MB` (`MAX_CERT_BYTES = 1048576`). 🟢
- Nem o arquivo `.pfx`/`.p12` nem a senha são gravados em disco ou banco de dados. 🟢
- Padrão ICP-Brasil no `CN` (`NOME:12345678000199` ou `NOME:12345678901`) separa o nome do documento formatado; se ausente, busca em `serialNumber`. 🟢
- Se houver cadeia de certificados, prioriza o certificado cuja extensão `basicConstraints` não tenha `cA = true`. 🟢
- Senha incorreta ou arquivo corrompido retorna `400`. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Extrair metadados de certificado A1 em memória | Must | `POST /api/clients/parse-certificate` retorna `{ name, company, document, documentType, email, certValidUntil, expired }` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Segurança | Processamento estritamente em memória sem persistência de senha/arquivo | `src/services/certificate.js:42-47` | 🟢 |
| Performance / Limite | Limite de 1 MB no payload binário | `src/services/certificate.js:4,57-59` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado um arquivo .pfx válido ICP-Brasil em Base64 e sua senha correta
Quando é enviado POST /api/clients/parse-certificate
Então retorna HTTP 200 com name, company, CNPJ/CPF formatado, email, certValidUntil (YYYY-MM-DD) e expired

Dado uma senha incorreta para o arquivo .pfx
Quando é enviado POST /api/clients/parse-certificate
Então retorna HTTP 400 com mensagem de senha incorreta ou certificado inválido
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01 | Must | Alimenta o cadastro de clientes e a validade usada nos alertas A1 |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/certificate.js` | `parseA1Certificate` | 🟢 |
| `src/server.js` | `POST /api/clients/parse-certificate` | 🟢 |
