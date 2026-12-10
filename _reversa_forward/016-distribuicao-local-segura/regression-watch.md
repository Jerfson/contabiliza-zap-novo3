# Regression Watch: Distribuição Desktop 100% Local e Segura

> Identificador: `016-distribuicao-local-segura`

## Regras sob vigilância

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|----|-------------------------|-----------------------------|---------------------|-------------------|
| W001 | `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 7) | Arquivos `.pfx`/`.p12` e senhas de Certificado A1 são processados apenas em memória sem persistência em disco | `presença` | Gravação de senha ou bytes de `.pfx`/`.p12` em `app_settings`, `clients` ou arquivo local |
| W002 | `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` (Regra 9) | Provisionamento automático de `evolution` em `127.0.0.1` quando runtime local existe, mantendo fallback para `LocalWhatsappProvider` quando ausente/desativado | `redação` | Quebra do fallback local em ambiente sem runtime empacotado ou em testes |

## Observações

- `OBS-01` (`_reversa_sdd/architecture.md#Dívidas Técnicas Identificadas`, item 4 — originalmente 🟡): Segredos internos em `app_settings` agora utilizam prefixo `dpapi:v1:` (Windows DPAPI) com leitura compatível de valores legados em texto claro.

## Histórico de re-extrações

<!-- Preenchido pelo /reversa quando rodar re-extração -->

## Arquivadas

<!-- Regras arquivadas após 3 re-extrações verdes -->
