# Adendo: Conexão QR Code e Webhook 1-Clique da Evolution API

- **Identificador da feature:** `013-evolution-qrcode-webhook-ui`
- **Data:** `2026-11-27`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-27.

## Resumo da entrega

Centralização do ciclo de conexão da instância Evolution API v2 na aba **Configurações**: criação automática de instância em `404`, exibição do QR Code na própria interface, desconexão (`logout`) e ativação do webhook `MESSAGES_UPSERT` com 1 clique (incluindo `?secret=` quando configurado). Entrega concluída com **6 de 6 ações** finalizadas em `actions.md` e `progress.jsonl` (`19/19` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `regra-nova` | `EvolutionWhatsappProvider` ganha `connect_instance`, `logout_instance` e `set_webhook` com timeout de 10s, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `Camada HTTP / API` | `delta-de-contrato-externo` | `app/routers/settings.py` expõe `POST /api/settings/evolution/connect`, `/logout` e `/webhook` sob `require_session`. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-alterada` | A aba **Configurações** exibe painel de QR Code, botão Desconectar e campo/botão para ativar o webhook na Evolution API. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/013-evolution-qrcode-webhook-ui/regression-watch.md`.

## Fontes

- `_reversa_forward/013-evolution-qrcode-webhook-ui/legacy-impact.md`
- `_reversa_forward/013-evolution-qrcode-webhook-ui/regression-watch.md`
- `_reversa_forward/013-evolution-qrcode-webhook-ui/requirements.md`
- `_reversa_forward/013-evolution-qrcode-webhook-ui/progress.jsonl`
- `_reversa_sdd/architecture.md`
