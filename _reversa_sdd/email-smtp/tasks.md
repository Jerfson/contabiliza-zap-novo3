# E-mail SMTP — Tarefas de Implementação

> Tarefas executáveis para reimplementar a unit `email-smtp` (`src/services/smtp.js`).

## Pré-requisitos
- [ ] Unit `configuracoes` implementada (`getRawSettings`)

## Tarefas

- [ ] T-01, Implementar `SmtpEmailProvider` com suporte a `starttls`, `tls` e `none`
  - Origem no legado: `src/services/smtp.js:126-259`
  - Critério de pronto: `testConnection` e `send` funcionam com validação de e-mail e UTF-8
  - Confiança: 🟢

- [ ] T-02, Implementar `resolveActiveEmailProvider` e rota `POST /api/settings/test-smtp`
  - Origem no legado: `src/services/smtp.js:261-274`, `src/server.js:295-307`
  - Critério de pronto: Retorna `null` quando desabilitado; testa com fallback para senha salva
  - Confiança: 🟢

## Tarefas de Teste
- [ ] TT-01, Testar `testConnection`, validação de e-mail ausente/inválido e envio com mock SMTP

## Ordem Sugerida
1. `T-01` → `T-02` → `TT-01`.

## Lacunas Pendentes (🔴)
Nenhuma lacuna bloqueante identificada.
