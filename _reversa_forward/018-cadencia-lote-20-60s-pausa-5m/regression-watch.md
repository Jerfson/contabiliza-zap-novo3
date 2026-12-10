# Regression Watch: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|---|---|---|---|---|
| W001 | `_reversa_sdd/addenda/015-delay-lote-evolution-api.md#Resumo da entrega` | Envios em lote pela `evolution_api` aplicam espera aleatória de `20–60s` por mensagem e pausa de `300s` a cada `20` envios, sem afetar `LocalWhatsappProvider` nem testes com `_client_factory`. | `presença` | Ausência de espera `20–60s` / pausa `300s` ou ocorrência de `sleep` real em modo local/testes. |
| W002 | `_reversa_sdd/addenda/017-lote-avulso-fila-antiban.md#Resumo da entrega` | `AdHocJobManager` mantém trava `409`, cancelamento imediato durante espera/pausa e expõe `delay_remaining_seconds` no status. | `presença` | `delay_remaining_seconds` ausente no status ou cancelamento bloqueado até o fim da pausa de 5 min. |

## Histórico de re-extrações

## Arquivadas
