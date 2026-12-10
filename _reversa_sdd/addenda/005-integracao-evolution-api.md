# Adendo: Aba de Configurações e Envio Real via Evolution API

- **Identificador da feature:** `005-integracao-evolution-api`
- **Data:** `2026-11-23`
- **Cenário:** `greenfield`

## Vigência

Vigente desde 2026-11-23.

## Resumo da entrega

Adição da aba **Configurações** para gerenciar o provedor de envio ativo (`local` vs. `evolution`), persistir URL base, nome da instância e API Key mascarada no banco local, testar a conectividade com a instância WhatsApp e disparar mensagens reais via Evolution API (com timeout de 10s e fallback seguro para o provedor local `wa.me`). Entrega concluída com **7 de 7 ações** finalizadas em `actions.md` e `progress.jsonl`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/prd.md` | `7. Dependências externas` | `componente-novo` | Passa a contar com integração real opcional via Evolution API v2 (RF-01, RF-03), mantendo o provedor local `wa.me` como fallback configurável. |
| `_reversa_sdd/sdd/reminder-dispatcher.md` | `6.1 Requisitos Principais` | `componente-novo` | Passa a incluir configuração persistida de provedor em `app_settings` (`GET/PUT /api/settings`) com mascaramento de API Key (RF-01, RF-04) e endpoint de teste de conexão (`POST /api/settings/test-evolution`, RF-02). |
| `_reversa_sdd/sdd/reminder-dispatcher.md` | `7. Requisitos Não-Funcionais` | `componente-novo` | Passa a suportar resolução dinâmica de provedor (`EvolutionWhatsappProvider` com timeout de 10s ou `LocalWhatsappProvider`) e registro de falhas com preservação do link `wa.me` para reenvio manual (RF-03). |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/005-integracao-evolution-api/regression-watch.md`.

## Fontes

- `_reversa_forward/005-integracao-evolution-api/legacy-impact.md`
- `_reversa_forward/005-integracao-evolution-api/regression-watch.md`
- `_reversa_forward/005-integracao-evolution-api/requirements.md`
- `_reversa_forward/005-integracao-evolution-api/progress.jsonl`
- `_reversa_sdd/prd.md`
- `_reversa_sdd/sdd/reminder-dispatcher.md`
