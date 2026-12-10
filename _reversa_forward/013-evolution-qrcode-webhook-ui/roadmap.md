# Roadmap: Conexão QR Code e Webhook 1-Clique da Evolution API

> Identificador: `013-evolution-qrcode-webhook-ui`
> Data: `2026-11-27`
> Requirements: `_reversa_forward/013-evolution-qrcode-webhook-ui/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

A feature estende `EvolutionWhatsappProvider` em `app/services/provider.py` com três métodos assíncronos reutilizando `_make_client()` e o timeout de 10s: `connect_instance()` (consulta `connectionState`; se `open` retorna conectado, se `404` cria via `POST /instance/create` e chama `GET /instance/connect/{instance}` para retornar `base64`/`code`), `logout_instance()` (`DELETE /instance/logout/{instance}`) e `set_webhook(webhook_url)` (`POST /webhook/set/{instance}` com `MESSAGES_UPSERT`). O roteador `app/routers/settings.py` expõe os endpoints autenticados `/api/settings/evolution/connect`, `/api/settings/evolution/logout` e `/api/settings/evolution/webhook`. Na interface (`public/index.html` e `public/app.js`), a aba **Configurações** ganha badge de status, botões **Conectar WhatsApp (QR Code)** e **Desconectar**, painel de exibição do QR Code em `<img>` e campo editável de URL + botão **Ativar Webhook na Evolution**.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Simplicidade e autocontenção (`_reversa_sdd/prd.md#6-restricoes`) | Reutiliza `EvolutionWhatsappProvider` e `httpx.AsyncClient` existentes, sem novas dependências | respeita |
| Segurança de segredos (`_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs`) | Credenciais e `evolution_webhook_secret` permanecem no backend; rotas sob `require_session` | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Se `connectionState` retornar `404`, criar instância via `POST /instance/create` (`integration: "WHATSAPP-BAILEYS"`, `qrcode: True`) e buscar QR Code | Evita que o usuário precise abrir o painel da Evolution API para criar a instância manualmente | Retornar erro 404 para o usuário | 🟢 |
| D-02 | Anexar `?secret=<token>` automaticamente na URL enviada ao `POST /webhook/set/{instance}` quando `evolution_webhook_secret` estiver salvo | Mantém compatibilidade direta com `POST /api/webhooks/evolution` já implementado | Exigir configuração manual de header | 🟢 |
| D-03 | Aceitar overrides opcionais (`evolution_url`, `evolution_instance`, `evolution_api_key`) no body das rotas, com fallback para `get_raw_settings(db)` | Segue exatamente o padrão de `POST /api/settings/test-evolution` | Obrigar salvar antes de qualquer ação | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente: todas as `[DÚVIDA]` foram resolvidas na sessão de `/reversa-clarify` em `2026-11-27`.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `provider` | `_reversa_sdd/code-analysis.md#9-provider-srcservicesproviderjs` | regra-alterada | `EvolutionWhatsappProvider` ganha `connect_instance`, `logout_instance` e `set_webhook` |
| `settings` | `_reversa_sdd/code-analysis.md#11-settings-srcservicessettingsjs` | contrato-novo | `app/routers/settings.py` expõe `/evolution/connect`, `/evolution/logout` e `/evolution/webhook` |
| `frontend` | `_reversa_sdd/code-analysis.md#12-frontend-public` | regra-alterada | Aba Configurações exibe status, painel QR Code, botão desconectar e ativação de webhook 1-clique |

## 6. Delta no modelo de dados

- Resumo das mudanças: nenhuma alteração de schema necessária; reutiliza `app_settings` existente (`evolution_url`, `evolution_instance`, `evolution_api_key`, `evolution_webhook_secret`).
- Detalhe completo em: `_reversa_forward/013-evolution-qrcode-webhook-ui/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| Gestão Evolution API via Configurações | HTTP | `_reversa_forward/013-evolution-qrcode-webhook-ui/interfaces/http-evolution-manage.md` |

## 8. Plano de migração

n/a (sem alterações de schema).

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Formato de payload de `POST /webhook/set/{instance}` variar entre subversões da Evolution v2 | médio | média | Enviar formato padrão v2 (`{"webhook": {"enabled": True, "url": ..., "events": ["MESSAGES_UPSERT"]}}`) e retornar mensagem clara caso a Evolution rejeite |
| QR Code expirar antes do usuário escanear | baixo | média | Permitir clicar novamente em **Conectar WhatsApp (QR Code)** ou **Atualizar Status** na mesma tela |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `regression-watch.md` gerado
- [ ] Suíte `pytest -p no:cacheprovider -v` passando 100% com testes novos cobrindo `connect_instance` (QR Code, já conectado, criação automática no `404`), `logout_instance`, `set_webhook` (com `secret`) e validação `400` sem credenciais

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-plan` | reversa |
