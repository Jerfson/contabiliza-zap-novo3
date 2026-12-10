# Adendo: Distribuição Desktop 100% Local e Segura

- **Identificador da feature:** `016-distribuicao-local-segura`
- **Data:** `2026-11-30`
- **Cenário:** `legado`

## Vigência

Vigente desde 2026-11-30.

## Resumo da entrega

Empacotamento do ContabilizaZap para distribuição comercial 100% local no Windows: interface desktop em janela nativa PyWebView com minimização para a bandeja do sistema (`pystray`), cifragem em repouso de segredos internos via Windows DPAPI (`app/services/crypto.py`), licenciamento offline Ed25519 vinculado ao HWID (`app/services/licensing.py`, `/api/license/*`, tela de ativação em `public/`), gerenciamento automático de PostgreSQL portátil + Evolution API v2 em `127.0.0.1` (`app/services/runtime_manager.py`) e scripts de build Nuitka / Inno Setup / geração de licenças em `app/packaging/`. Entrega concluída com **15 de 15 ações** finalizadas em `actions.md` e `progress.jsonl` (`31/31` testes passando em `pytest`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `Camada de Persistência` | `regra-alterada` | `app/core/db.py` passa a resolver `CONTABILIZAZAP_DATA_DIR` / `%LOCALAPPDATA%\ContabilizaZap\data` no modo desktop/frozen, mantendo `./data` em dev/testes, ver `legacy-impact.md`. |
| `_reversa_sdd/architecture.md` | `Dívidas Técnicas Identificadas` | `regra-alterada` | `app/services/settings.py` cifra `evolution_api_key`, `evolution_webhook_secret` e `smtp_password` via Windows DPAPI (`dpapi:v1:`) com leitura retrocompatível de texto claro. |
| `_reversa_sdd/architecture.md` | `Camada HTTP / API` | `delta-de-contrato-externo` | `app/routers/licensing.py` expõe `GET /api/license/status` e `POST /api/license/activate`; `app/core/deps.py` valida licença quando em modo desktop/enforced. |
| `_reversa_sdd/architecture.md` | `Camada de Apresentação` | `regra-alterada` | `public/index.html` e `public/app.js` exibem tela de ativação por HWID antes do login quando a licença está ausente/expirada; `app/desktop.py` encapsula em janela PyWebView + bandeja `pystray`. |
| `_reversa_sdd/architecture.md` | `Camada de Serviços` | `componente-novo` | Novos serviços `app/services/crypto.py`, `app/services/licensing.py` e `app/services/runtime_manager.py` para DPAPI, Ed25519/HWID e subida de Postgres portátil + Evolution API v2 em `127.0.0.1`. |
| `_reversa_sdd/domain.md` | `Regras de Negócio Implícitas e Explícitas` | `regra-alterada` | Regra 9 agora provisiona automaticamente `provider_mode = "evolution"` em `127.0.0.1` quando o runtime local empacotado existe, mantendo fallback para `LocalWhatsappProvider`. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/016-distribuicao-local-segura/regression-watch.md`.

## Fontes

- `_reversa_forward/016-distribuicao-local-segura/legacy-impact.md`
- `_reversa_forward/016-distribuicao-local-segura/regression-watch.md`
- `_reversa_forward/016-distribuicao-local-segura/requirements.md`
- `_reversa_forward/016-distribuicao-local-segura/progress.jsonl`
- `_reversa_sdd/architecture.md`
- `_reversa_sdd/domain.md`
