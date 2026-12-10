# E-mail SMTP — Design Técnico

> Design técnico da unit `email-smtp` extraído de `src/services/smtp.js`.

## Interface

| Método | Caminho | Entrada | Saída | Status codes |
|---|---|---|---|---|
| POST | `/api/settings/test-smtp` | `{ smtp_host?, smtp_port?, smtp_secure?, smtp_user?, smtp_password?, smtp_from? }` | `{ ok, message }` | 200, 401 |

| Símbolo | Assinatura | Retorno | Observação |
|---|---|---|---|
| `SmtpEmailProvider.testConnection` | `()` | `Promise<{ ok, message }>` | Abre sessão, autentica e envia `QUIT` |
| `SmtpEmailProvider.send` | `({ client, message, subject })` | `Promise<{ ok, channel, error? }>` | Valida `EMAIL_REGEX`, envia `MAIL FROM`/`RCPT TO`/`DATA` |
| `resolveActiveEmailProvider` | `(db)` | `SmtpEmailProvider \| null` | Retorna `null` se desabilitado ou incompleto |

## Fluxo Principal
1. `openAuthenticatedSession` conecta via `net`/`tls`, lê banner `220`, envia `EHLO balcao.local`.
2. Se `secure === 'starttls'`, envia `STARTTLS` (`220`), faz upgrade TLS e reenvia `EHLO`.
3. Se `user` e `password` estiverem preenchidos, executa `AUTH LOGIN` em Base64.
4. No `send`, codifica `Subject` com `=?UTF-8?B?...?=` e normaliza quebras de linha `\r\n` + *dot-stuffing*.

## Fluxos Alternativos
- **Host ou remetente ausentes em `testConnection`:** Retorna `{ ok: false }` imediatamente.
- **Erro de socket/SMTP:** Destrói socket no `finally` e retorna `{ ok: false, error }`.

## Dependências
- `node:net`, `node:tls` (na migração para Python, equivalente nativo é `smtplib` + `ssl`).
- `src/services/settings.js` — `getRawSettings`.

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---|---|---|
| Funções `connectFn` e `upgradeTlsFn` injetáveis para testes offline | `src/services/smtp.js:135-136` | 🟢 |

## Estado Interno
- Stateless; conexões abertas e encerradas por envio.

## Observabilidade
- Falhas de envio retornam no objeto de resultado e são gravadas em `dispatch_logs` pelo `dispatcher`.

## Riscos e Lacunas
- 🟡 Na migração para Python, recomenda-se usar `smtplib.SMTP` / `smtplib.SMTP_SSL` padrão ao invés de reimplementar o parser de linhas SMTP em sockets brutos.
