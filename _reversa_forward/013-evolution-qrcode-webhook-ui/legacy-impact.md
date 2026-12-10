# Legacy Impact: Conexão QR Code e Webhook 1-Clique da Evolution API

> Data: `2026-11-27`
> Identificador: `013-evolution-qrcode-webhook-ui`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths`: `package.json`, `README.md`, `src/**`, `public/**`, `tests/**`, `data/**`, `pyproject.toml`, `requirements.txt`, `app/**`, `tests_py/**`)

## Resumo de arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/schemas/settings.py` | `settings` | `delta-de-contrato-externo` | LOW | Adiciona `EvolutionWebhookConfigRequest` |
| `app/services/provider.py` | `provider` | `regra-nova` | MEDIUM | Adiciona `connect_instance` (com auto-criação no `404`), `logout_instance` e `set_webhook` |
| `app/routers/settings.py` | `settings` | `delta-de-contrato-externo` | MEDIUM | Expõe `/api/settings/evolution/connect`, `/logout` e `/webhook` |
| `public/index.html` | `frontend` | `regra-alterada` | LOW | Adiciona botões Conectar QR Code, Desconectar, painel de QR Code e campo/botão Ativar Webhook |
| `public/app.js` | `frontend` | `regra-alterada` | LOW | Liga eventos da aba Configurações às novas rotas da Evolution API |
| `tests_py/test_providers.py` | `provider` | `componente-novo` | LOW | Teste completo de `connect_instance`, criação em `404`, `set_webhook`, `logout_instance` e erro `400` |

## Diff conceitual por componente

- **Provedor (`provider`):** `EvolutionWhatsappProvider` passa a gerenciar ciclo completo de instância (criar se `404`, obter QR Code, desconectar e configurar webhook `MESSAGES_UPSERT`).
- **Configurações (`settings` / `frontend`):** a aba Configurações centraliza conexão QR Code e ativação de webhook em 1 clique.

## Preservadas

- Timeout de `10` segundos em todas as chamadas HTTP à Evolution API.
- Mascaramento e preservação de `evolution_api_key` e `evolution_webhook_secret`.

## Modificadas

- `EvolutionWhatsappProvider` e aba Configurações passam a suportar gestão direta da instância e webhook.
