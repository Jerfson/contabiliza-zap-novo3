# Certificado A1 — Design Técnico

> Design técnico da unit `certificado-a1` extraído de `src/services/certificate.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| POST | `/api/clients/parse-certificate` | `{ fileBase64: string, password?: string }` | `{ name, company, document, documentType, email, certValidUntil, expired }` | 200, 400, 401 |

## Fluxo Principal
1. Remove prefixo `data:...;base64,` e decodifica para bytes; rejeita vazio ou `> 1 MB` (`400`).
2. Faz parsing ASN.1/PKCS#12 com `node-forge` (`pkcs12FromAsn1`) e obtém `certBag`.
3. Seleciona certificado folha (`!bc || !bc.cA`).
4. Extrai `CN`, `O`, `serialNumber`, `E`/`emailAddress` e `subjectAltName`.
5. Formata CNPJ (`XX.XXX.XXX/XXXX-XX`) ou CPF (`XXX.XXX.XXX-XX`) e calcula `certValidUntil` (`YYYY-MM-DD`) e `expired`.

## Fluxos Alternativos
- **Exceção no parsing PKCS#12:** Captura erro e lança `AppError('Senha incorreta ou arquivo de certificado A1 inválido.', 400)`.
- **Empresa ausente em `O`:** Se `documentType === 'CNPJ'`, usa `cleanName` como fallback de `company`.

## Dependências
- `node-forge` (`^1.4.4`) — decodificação ASN.1, PKCS#12 e X.509.
- `src/services/clients.js` — `AppError`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Uso de `node-forge` para leitura PKCS#12 em JS puro | `src/services/certificate.js:1,63-67` | 🟢 |

## Estado Interno
- Stateless; nenhum dado armazenado.

## Observabilidade
- Sem logs dedicados; erros mapeados para `400`.

## Riscos e Lacunas
- 🟡 Certificados com algoritmos modernos (AES-256-CBC/PBKDF2-SHA256) podem exigir biblioteca criptográfica atualizada na nova stack (ex: `cryptography` em Python suporta nativamente).
