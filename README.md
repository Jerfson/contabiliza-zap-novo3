# ContabilizaZap — Lembretes Contábeis

Sistema web para escritórios de contabilidade gerenciarem clientes, templates de mensagens personalizadas, lembretes automáticos (extratos de maquininha, impostos, certificados A1 e avisos avulsos) e controle de recebimento por competência via WhatsApp (Evolution API ou link `wa.me`).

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
- **Clientes & Certificados A1:** cadastro, importação CSV, leitura de validade `.pfx`/`.p12` em memória, importação em lote de certificados a partir de pasta e alertas preventivos automáticos por marcos (`30, 15, 7, 0` dias e vencidos).
- **Templates, Regras Automáticas & Disparos Avulsos:** placeholders `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}`, `{{tipo}}`; criação e edição de regras mensais (`day_of_month` 1–28 e horário `send_time` `HH:MM`) com idempotência por competência; disparos avulsos em lote com acompanhamento de progresso e cancelamento.
- **Cadência Anti-Banimento (Evolution API):** intervalo aleatório de 20 a 60 segundos entre envios e pausa de 5 minutos a cada 20 mensagens enviadas.
- **Histórico & Reenvio (Retry):** filtros por cliente, categoria, status, competência e período; reenvio manual individual ou em lote para falhas e retentativa automática (`retry_count < 3`).
- **Recebimentos por Competência & Conferência:** controle mensal (`Pendente`, `Em conferência`, `Recebido`) que pula clientes já entregues/em conferência nas regras automáticas, com aprovação ou rejeição (com aviso opcional no WhatsApp).
- **Evolution API integrada na UI:** conexão via QR Code (com criação automática da instância), desconexão, ativação do webhook `MESSAGES_UPSERT` em 1 clique e recebimento automático de anexos via `POST /api/webhooks/evolution` (incluindo resolução de contatos `@lid`).
- **Segurança & Licenciamento:** autenticação com rate limit, criptografia de segredos armazenados no SQLite e verificação/ativação de licença.

## Estrutura
- `app/main.py`: factory FastAPI (`create_app`), arquivos estáticos (`public/`) e agendador periódico a cada 60 segundos (`_scheduler_loop`).
- `app/core/`: conexão SQLite e migrações idempotentes (`db.py`), dependências (`deps.py`) e erros (`errors.py`).
- `app/routers/`: rotas REST (`auth.py`, `clients.py`, `dispatch.py`, `licensing.py`, `receipts.py`, `settings.py`, `templates.py`, `webhooks.py`).
- `app/schemas/`: modelos Pydantic de entrada/validação (`auth.py`, `clients.py`, `dispatch.py`, `receipts.py`, `settings.py`, `templates.py`).
- `app/services/`: regras de negócio (`auth.py`, `certificate.py`, `cert_alerts.py`, `clients.py`, `crypto.py`, `csv_import.py`, `dispatcher.py`, `licensing.py`, `provider.py`, `receipts.py`, `rules.py`, `settings.py`, `templates.py`, `webhook.py`).
- `public/`: interface web SPA (`index.html`, `app.js`, `styles.css`, `favicon.ico`).
- `tests_py/`: suíte de testes automatizados (`test_adhoc_batch.py`, `test_auth.py`, `test_batch_delay.py`, `test_certificate.py`, `test_core.py`, `test_crypto_and_paths.py`, `test_csv_import.py`, `test_licensing.py`, `test_providers.py`, `test_receipts.py`, `test_retry.py`, `test_rule_schedule_time.py`, `test_webhook_review.py`).
