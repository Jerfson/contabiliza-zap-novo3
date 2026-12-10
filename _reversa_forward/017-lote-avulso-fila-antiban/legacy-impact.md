# Legacy Impact: Envio em Lote no Aviso Avulso com Fila e Proteção Anti-Banimento

> Identificador: `017-lote-avulso-fila-antiban`
> Data: `2026-12-10`
> Política de edição do legado: `allowLegacyEdits: true` (`allowedPaths` inclui `app/**`, `public/**`, `tests_py/**`)

## Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|---|---|---|---|---|
| `app/schemas/settings.py` | Configurações (`_reversa_sdd/configuracoes/design.md`) | `delta-de-contrato-externo` | LOW | Adiciona `adhoc_batch_size`, `adhoc_block_pause_min_seconds` e `adhoc_block_pause_max_seconds` em `SettingsUpdate` |
| `app/services/settings.py` | Configurações (`_reversa_sdd/configuracoes/design.md`) | `regra-nova` | MEDIUM | Valida limites (`1..500`, `0..3600`, `min <= max`) e persiste em `app_settings` com fallback padrão (`20`, `120`, `180`) |
| `app/services/dispatcher.py` | Disparador (`_reversa_sdd/disparador/design.md`) | `regra-alterada` | MEDIUM | Estende `apply_evolution_batch_delay` com pausa configurável entre blocos e adiciona `AdHocJobManager` assíncrono com trava `409` e cancelamento |
| `app/routers/dispatch.py` | Disparador (`_reversa_sdd/disparador/design.md`) | `delta-de-contrato-externo` | MEDIUM | Expõe `/api/dispatch/adhoc/start`, `/api/dispatch/adhoc/status` e `/api/dispatch/adhoc/cancel` mantendo `/api/dispatch/adhoc` intacto |
| `public/index.html` | Apresentação (`_reversa_sdd/architecture.md#Visão Geral Arquitetural`) | `regra-alterada` | LOW | Adiciona campos de cadência em Configurações e barra de progresso + botão **Cancelar Envio** em Aviso Avulso |
| `public/app.js` | Apresentação (`_reversa_sdd/architecture.md#Visão Geral Arquitetural`) | `regra-alterada` | MEDIUM | Usa `/adhoc/start` + polling de `/status` + `/cancel`, trava botão, pede confirmação para envio global e corrige toast de falha/parcial |
| `tests_py/test_adhoc_batch.py` | Testes | `componente-novo` | LOW | Valida pausa entre blocos, `/start`, `/status`, `/cancel`, conflito `409` e validação de settings |

## Diff conceitual por componente

- **Disparador:** `send_adhoc` síncrono permanece preservado para compatibilidade, agora compartilhando `_prepare_adhoc_context` e pausa entre blocos com `AdHocJobManager`, que executa o lote em `asyncio.Task` com cancelamento imediato durante pausas.
- **Configurações:** Três novas chaves opcionais em `app_settings` controlam tamanho de bloco e pausa estendida entre blocos sem alterar DDL.
- **Apresentação:** A aba Aviso Avulso deixa de bloquear esperando uma requisição HTTP longa, exibe progresso e botão de cancelamento, solicita confirmação quando não há filtro/seleção e exibe toast de erro/ressalva quando há falhas.

## Preservadas

- Intervalo aleatório de `8.0` a `15.0` segundos entre mensagens consecutivas pela `evolution_api` dentro do mesmo bloco (`_reversa_sdd/addenda/015-delay-lote-evolution-api.md`).
- Contrato síncrono de `POST /api/dispatch/adhoc` para chamadores legados e testes (`_reversa_sdd/disparador/requirements.md#RF-03`).
- Idempotência de regras automáticas por competência e envio simultâneo de e-mail SMTP (`_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas`).

## Modificadas

- Disparo de Aviso Avulso na interface agora executa via fila assíncrona em segundo plano (`/api/dispatch/adhoc/start` + polling `/status`) com trava de concorrência (`409`), pausa estendida configurável entre blocos e feedback fiel de erro (`sent == 0`).
