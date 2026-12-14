# Cápsula de Reprodução - BUG-20261213-WP12

- **Ambiente:** Windows, Python 3.11.9, SQLite (`data/balcao.sqlite`)
- **Classificação:** Determinístico (100% reproduzível)

## Evidência no banco de dados (`data/balcao.sqlite`)

Consulta somente leitura em `clients` e `dispatch_logs`:
- Cliente ID `50` (`A C MENDES JUNIOR LTDA`): `whatsapp = '989984714199'` (comprimento 12, não inicia com `55`). Todos os demais 55 clientes possuem DDI `55` (12 ou 13 dígitos).
- `dispatch_logs` IDs `13`, `14`, `16`, `17` (regra `8` e avulso, canal `evolution_api`): `status = 'falhou'`, `error_message = "{'jid': '989984714199@s.whatsapp.net', 'exists': False, 'number': '989984714199'}"`.

## Reprodução no código

1. `app/services/clients.py:18-27` (`normalize_whatsapp`):
   - `normalize_whatsapp("989984714199")` retorna `"989984714199"` sem erro e sem DDI `55`, porque `len(digits) == 12` passa pela faixa `10..15` e não entra no `if len(digits) in (10, 11)`.
2. `app/services/provider.py:307-325` (`EvolutionWhatsappProvider.send`):
   - Quando a Evolution API retorna HTTP 400 com `message: [{"jid": "989984714199@s.whatsapp.net", "exists": False, "number": "989984714199"}]`, o código serializa o dict bruto com `str(item)` em vez de informar claramente que o número não possui WhatsApp ativo.
