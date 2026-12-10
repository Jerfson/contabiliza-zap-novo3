# Contrato HTTP: Licenciamento Offline (`/api/license/*`)

> Identificador: `016-distribuicao-local-segura`
> Data: `2026-11-30`

## 1. `GET /api/license/status`

Retorna o estado atual da licença na máquina e o identificador de hardware (HWID) para que o cliente possa enviar ao vendedor e receber sua chave de ativação. Acesso liberado mesmo sem sessão autenticada ou licença ativa.

- **Response `200 OK`:**
```json
{
  "active": true,
  "hwid": "A1B2-C3D4-E5F6-7890",
  "license_type": "lifetime",
  "licensee": "Escritório Exemplo Ltda",
  "expires_at": null,
  "reason": null
}
```
Quando inválida/ausente/expirada:
```json
{
  "active": false,
  "hwid": "A1B2-C3D4-E5F6-7890",
  "license_type": null,
  "licensee": null,
  "expires_at": null,
  "reason": "Licença não encontrada para esta máquina."
}
```

## 2. `POST /api/license/activate`

Recebe a chave de licença assinada (Ed25519), valida assinatura, HWID e validade (se houver), e persiste em `app_settings`.

- **Request:**
```json
{
  "license_key": "CZ1.<payload_base64url>.<signature_base64url>"
}
```
- **Response `200 OK`:** Mesmo formato de `GET /api/license/status` com `"active": true`.
- **Erros:**
  - `400 Bad Request`: Formato de chave inválido, assinatura corrompida, HWID incompatível ou licença expirada.

## 3. Guarda de Licença nas rotas `/api/*`

Quando o modo de licenciamento estiver ativo (`CONTABILIZAZAP_ENFORCE_LICENSE=1` ou modo desktop empacotado), requisições a rotas funcionais (`/api/clients/*`, `/api/templates/*`, `/api/dispatch/*`, `/api/receipts/*`, `/api/settings/*`) sem licença válida retornam:

- **Response `403 Forbidden`:**
```json
{
  "error": "Licença ausente, expirada ou inválida para este computador.",
  "code": "LICENSE_REQUIRED"
}
```
*(Rotas `/api/license/*` e `/api/auth/status` permanecem acessíveis para permitir a ativação pela interface.)*
