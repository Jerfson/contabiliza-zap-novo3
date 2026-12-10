# Onboarding: Reenvio e Retry de Falhas no Histórico

> Identificador: `010-reenvio-retry-falhas`
> Data: `2026-11-27`

## 1. Pré-requisitos

1. Ambiente Python 3.11+ com dependências instaladas (`requirements.txt` / `pyproject.toml`).
2. Servidor rodando localmente (`python -m app.main`) ou testes via `pytest -p no:cacheprovider -v`.
3. Opcional para teste real: Evolution API rodando no Docker Desktop e configurada na aba **Configurações**.

## 2. Passo a passo para testar manualmente

1. Faça login na interface web.
2. Provoque uma falha controlada (ex.: pause o container da Evolution API no Docker Desktop e faça um disparo avulso em **Disparos**).
3. Acesse a aba **Histórico de Envios** e filtre pelo status **Falhou**.
4. Verifique que a linha exibe o status `falhou` e o botão **Reenviar**.
5. Religar o container da Evolution API no Docker Desktop.
6. Clique em **Reenviar** na linha com falha (ou em **Reenviar falhas** para o lote filtrado).
7. Confirme que o status muda para `enviado`, o contador de tentativas exibe `1` (`retry_count = 1`) e o botão **Reenviar** desaparece daquela linha.
