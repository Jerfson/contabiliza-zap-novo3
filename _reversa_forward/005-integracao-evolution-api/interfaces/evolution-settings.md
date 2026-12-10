# Interface: Configurações e Evolution API

## `GET /api/settings`
- **Response `200 JSON`**:
  ```json
  {
    "provider_mode": "local",
    "evolution_url": "https://evo.exemplo.com",
    "evolution_instance": "contabilidade",
    "has_evolution_api_key": true,
    "evolution_api_key_masked": "••••••••"
  }
  ```

## `PUT /api/settings`
- **Request JSON**: `{ "provider_mode", "evolution_url", "evolution_instance", "evolution_api_key" }`
- Se `evolution_api_key` vier vazio (`""` ou omitido), mantém a chave já salva no banco.

## `POST /api/settings/test-evolution`
- **Request JSON** (opcional): pode enviar `{ evolution_url, evolution_instance, evolution_api_key }` para testar antes de salvar, ou usar os valores salvos.
- **Response `200 JSON`**: `{ "ok": true, "state": "open", "message": "Instância conectada (open)." }`.
