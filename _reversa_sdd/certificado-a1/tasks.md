# Certificado A1 — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `certificado-a1` (`src/services/certificate.js`).

## Pré-requisitos
- [ ] Biblioteca PKCS#12 / X.509 disponível na stack alvo (ex: `cryptography` em Python)

## Tarefas

- [ ] T-01, Implementar decodificação Base64, validação de 1 MB e abertura PKCS#12 em memória
  - Origem no legado: `src/services/certificate.js:47-81`
  - Critério de pronto: Rejeita vazio, `> 1 MB` e senha errada com HTTP `400`
  - Confiança: 🟢

- [ ] T-02, Implementar extração de `CN`, `O`, `CNPJ`/`CPF`, e-mail (`subject`/`SAN`), `certValidUntil` e `expired`
  - Origem no legado: `src/services/certificate.js:6-40,83-120`
  - Critério de pronto: Extrai padrão ICP-Brasil `NOME:DOCUMENTO` e seleciona certificado folha
  - Confiança: 🟢

- [ ] T-03, Expor rota `POST /api/clients/parse-certificate` protegida por sessão
  - Origem no legado: `src/server.js:187-190`
  - Critério de pronto: Retorna JSON completo com status `200`
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar parsing de `.pfx` válido (CNPJ/CPF, e-mail, validade) e erro `400` com senha incorreta

## Ordem Sugerida
1. `T-01` → `T-02` → `T-03` → `TT-01`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
