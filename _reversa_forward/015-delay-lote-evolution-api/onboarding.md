# Onboarding de Teste: Intervalo Aleatório em Envios em Lote

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`

1. Rode `pytest -p no:cacheprovider -v` para validar o comportamento sem espera real (via mock de `asyncio.sleep`).
2. Em produção com Evolution API ativa (`provider_mode = "evolution"`), ao processar uma regra ou aviso avulso com 2 ou mais clientes, o 1º envio sai imediatamente e os próximos aguardam entre `8` e `15` segundos cada.
3. No modo `local` (`wa.me`), os envios continuam instantâneos.
