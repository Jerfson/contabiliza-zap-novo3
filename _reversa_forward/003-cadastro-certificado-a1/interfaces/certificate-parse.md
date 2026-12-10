# Interface: Leitura de Certificado Digital A1

## `POST /api/clients/parse-certificate`
- **Request JSON**:
  ```json
  {
    "fileBase64": "<base64 do arquivo .pfx/.p12>",
    "password": "<senha do certificado>"
  }
  ```
- **Response `200 JSON`**:
  ```json
  {
    "name": "EMPRESA TESTE LTDA",
    "company": "EMPRESA TESTE LTDA",
    "document": "12.345.678/0001-99",
    "documentType": "CNPJ",
    "email": "contato@empresateste.com.br",
    "certValidUntil": "2027-11-23",
    "expired": false
  }
  ```
- **Erros**:
  - `400` se arquivo ausente, maior que 1 MB, formato inválido ou senha incorreta.
