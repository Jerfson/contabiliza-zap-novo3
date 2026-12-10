# Investigation: Intervalo Aleatório em Envios em Lote na Evolution API

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`

## 1. Análise do código atual

- `app/services/dispatcher.py` possui dois loops principais de envio em lote: `process_rules_for_date` (regras automáticas) e `send_adhoc` (avisos avulsos).
- `EvolutionWhatsappProvider` em `app/services/provider.py` define `self.channel = "evolution_api"` e `self._client_factory` (usado nos testes para injetar `httpx.MockTransport` sem rede).
- Ao verificar `getattr(provider, "channel", "") == "evolution_api"` e `getattr(provider, "_client_factory", None) is None`, aplicamos o delay somente em envios reais pela Evolution API.
