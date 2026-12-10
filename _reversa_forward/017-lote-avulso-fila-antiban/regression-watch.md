# Regression Watch: Envio em Lote no Aviso Avulso com Fila e Proteção Anti-Banimento

> Identificador: `017-lote-avulso-fila-antiban`

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega` | `apply_evolution_batch_delay` continua aplicando 8–15s dentro do bloco e pausa estendida configurável (padrão 120–180s) a cada `adhoc_batch_size` (padrão 20) envios pela `evolution_api`, sem afetar `LocalWhatsappProvider` | `redação` | Ausência da pausa estendida entre blocos ou regressão no delay 8–15s / fallback local |
| W002 | `_reversa_sdd/disparador/requirements.md#RF-03` | `POST /api/dispatch/adhoc` síncrono permanece compatível e `/api/dispatch/adhoc/start`, `/status`, `/cancel` gerenciam lote assíncrono único (`409` em concorrência) | `presença` | Remoção de `/api/dispatch/adhoc` ou ausência de `/adhoc/start`, `/status`, `/cancel` |

## Observações

- `RF-05` e `RF-07` no frontend (`public/app.js`: confirmação antes de envio global e toast de erro quando `sent == 0`) devem ser preservados em futuras edições da aba Aviso Avulso.

## Histórico de re-extrações

## Arquivadas
