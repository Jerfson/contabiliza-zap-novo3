# Roadmap: Canal de Envio por E-mail (SMTP)

> Identificador: `008-canal-email-smtp`
> Data: `2026-11-23`
> Requirements: `_reversa_forward/008-canal-email-smtp/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Implementar um cliente SMTP leve e autocontido em `src/services/smtp.js` usando exclusivamente módulos nativos do Node.js (`node:net` e `node:tls`), preservando a portabilidade zero-dependência do projeto. Estender `src/services/settings.js` para armazenar `smtp_enabled`, `smtp_host`, `smtp_port`, `smtp_secure`, `smtp_user`, `smtp_password` (mascarada) e `smtp_from` na tabela `app_settings`. Integrar `emailProvider` em `src/services/dispatcher.js` para envio simultâneo automático (WhatsApp + E-mail) quando `smtp_enabled` estiver ativo, registrando falhas de cliente sem e-mail (`"Cliente sem e-mail cadastrado."`) e erros SMTP isoladamente no histórico.

## 2. Princípios aplicados

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| Portabilidade local (`_reversa_sdd/prd.md#6`) | Cliente SMTP implementado sobre `node:net` e `node:tls` nativos, sem dependências externas obrigatórias | respeita |
| Proteção de credenciais (`_reversa_sdd/addenda/005-integracao-evolution-api.md`) | `smtp_password` nunca é exposta em texto claro no `GET /api/settings` e é preservada quando omitida no `PUT` | respeita |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Cliente SMTP nativo com `node:net` + `node:tls` suportando TLS implícito (`465`), `STARTTLS` (`587`) e `AUTH LOGIN`/`PLAIN` | Mantém zero dependências de rede/instalação e permite injetar transporte em testes unitários | Instalar `nodemailer` via npm (adiciona árvore de dependências externa) | 🟢 |
| D-02 | Envio simultâneo no `dispatcher.js` gravando um log por canal (`whatsapp_local`/`evolution_api` + `email_smtp`) | Mantém rastreabilidade independente por canal no histórico e isola falhas de e-mail do envio WhatsApp | Um único log misto para os dois canais | 🟢 |
| D-03 | Cliente sem e-mail cadastrado retorna `{ ok: false, channel: 'email_smtp', error: 'Cliente sem e-mail cadastrado.' }` | Atende RN-05 sem interromper o lote nem o disparo paralelo de WhatsApp | Pular silenciosamente | 🟢 |

## 4. Premissas

> Nenhuma premissa pendente.

## 5. Delta arquitetural

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| `smtp-provider` (`src/services/smtp.js`) | `_reversa_sdd/prd.md#7` | `componente-novo` | `SmtpEmailProvider` (envio, `testConnection`, timeout 10s) e `resolveActiveEmailProvider` |
| `settings` (`src/services/settings.js`) | `_reversa_sdd/addenda/005-integracao-evolution-api.md` | `regra-alterada` | Adiciona `smtp_enabled`, `smtp_host`, `smtp_port`, `smtp_secure`, `smtp_user`, `smtp_password` (mascarada) e `smtp_from` |
| `reminder-dispatcher` (`src/services/dispatcher.js`) | `_reversa_sdd/sdd/reminder-dispatcher.md#6` | `regra-alterada` | `processRulesForDate`, `sendAdHoc` e `sendCertificateRenewalReminder` disparam também em `emailProvider` quando habilitado |
| `http-server` (`src/server.js`) | `_reversa_sdd/addenda/005-integracao-evolution-api.md` | `contrato-alterado` | Adiciona `POST /api/settings/test-smtp` e injeta `resolveActiveEmailProvider(db)` nos disparos |
| `web-ui` (`public/index.html`, `public/app.js`) | `_reversa_sdd/addenda/005-integracao-evolution-api.md` | `regra-alterada` | Adiciona formulário de E-mail (SMTP) e botão "Testar Conexão SMTP" na aba Configurações |

## 6. Delta no modelo de dados

- Resumo das mudanças: nenhuma nova tabela; novas chaves na tabela `app_settings` (`smtp_enabled`, `smtp_host`, `smtp_port`, `smtp_secure`, `smtp_user`, `smtp_password`, `smtp_from`).
- Detalhe completo em: `_reversa_forward/008-canal-email-smtp/data-delta.md`

## 7. Delta de contratos externos

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| Configurações SMTP e Teste de Conexão | HTTP | `_reversa_forward/008-canal-email-smtp/interfaces/smtp-settings.md` |

## 8. Plano de migração

n/a (novas chaves em `app_settings` assumem padrão seguro `smtp_enabled = 'false'`).

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Servidores SMTP corporativos exigirem STARTTLS ou TLS implícito | médio | alta | Suportar explicitamente `tls` (porta 465), `starttls` (porta 587) e `none` (porta 25/testes) |
| Testes existentes de `dispatcher.js` terem comportamento alterado | alto | baixa | `smtp_enabled` inicia `false` por padrão; envio simultâneo só ocorre quando habilitado |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `tests/smtp.test.js` cobrindo mascaramento de senha, teste de conexão, envio simultâneo e cliente sem e-mail
- [ ] `npm test` passando integralmente
- [ ] `regression-watch.md` gerado

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-plan` | reversa |
