# ContabilizaZap — Lembretes Contábeis

Sistema web para escritórios de contabilidade gerenciarem clientes, templates de mensagens personalizadas, lembretes automáticos (extratos de maquininha, impostos, certificados A1 e avisos avulsos) e controle de recebimento por competência via WhatsApp (Evolution API ou link `wa.me`) e E-mail (SMTP).

## Requisitos
- Python 3.11+
- Dependências em `requirements.txt` / `pyproject.toml` (`fastapi`, `uvicorn`, `pydantic`, `httpx`, `cryptography`)

## Instalação
```powershell
pip install -r requirements.txt
```

## Como executar
Modo padrão local (`127.0.0.1:3000`):
```powershell
python -m app.main
```

Para receber webhooks da **Evolution API rodando no Docker Desktop** (`host.docker.internal:3000`):
```powershell
$env:HOST="0.0.0.0"; python -m app.main
```

Acesse `http://localhost:3000` (ou `http://127.0.0.1:3000`).

## Como rodar os testes
```powershell
pytest -p no:cacheprovider -v
```
*(A flag `-p no:cacheprovider` evita travamentos do cache do `pytest` em pastas sincronizadas pelo OneDrive.)*

## Principais funcionalidades
- **Clientes & Certificados A1:** cadastro, importação CSV, leitura de validade `.pfx`/`.p12` em memória e alertas preventivos automáticos por marcos (`30, 15, 7, 0` dias e vencidos).
- **Templates & Regras Automáticas:** placeholders `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}`, agendamento mensal (`day_of_month` 1–28) com idempotência por competência.
- **Histórico & Reenvio (Retry):** filtros por cliente, categoria, status, competência e período; reenvio manual individual ou em lote para falhas e retentativa automática horária (`retry_count < 3`).
- **Recebimentos por Competência & Conferência:** controle mensal (`Pendente`, `Em conferência`, `Recebido`) que pula clientes já entregues/em conferência nas regras automáticas, com aprovação ou rejeição (com aviso opcional no WhatsApp).
- **Evolution API integrada na UI:** conexão via QR Code (com criação automática da instância), desconexão, ativação do webhook `MESSAGES_UPSERT` em 1 clique e recebimento automático de anexos via `POST /api/webhooks/evolution`.

## Estrutura
- `app/main.py`: factory FastAPI (`create_app`), arquivos estáticos (`public/`) e agendador horário (`_scheduler_loop`).
- `app/core/`: conexão SQLite e migrações idempotentes (`db.py`), dependências (`deps.py`) e erros (`errors.py`).
- `app/routers/`: rotas REST (`auth.py`, `clients.py`, `templates.py`, `dispatch.py`, `receipts.py`, `settings.py`, `webhooks.py`).
- `app/schemas/`: modelos Pydantic de entrada/validação.
- `app/services/`: regras de negócio (`auth.py`, `clients.py`, `csv_import.py`, `certificate.py`, `cert_alerts.py`, `templates.py`, `rules.py`, `dispatcher.py`, `provider.py`, `smtp.py`, `settings.py`, `receipts.py`, `webhook.py`).
- `public/`: interface web SPA (`index.html`, `app.js`, `styles.css`).
- `tests_py/`: suíte de testes automatizados (`test_auth.py`, `test_certificate.py`, `test_core.py`, `test_csv_import.py`, `test_providers.py`, `test_receipts.py`, `test_retry.py`, `test_webhook_review.py`).
# contabiliza-zap-novo
