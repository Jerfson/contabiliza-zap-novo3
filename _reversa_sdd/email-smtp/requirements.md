# E-mail SMTP

> Especificação funcional da unit `email-smtp` extraída de `src/services/smtp.js` e `src/server.js`.

## Visão Geral
Canal secundário de notificação via protocolo SMTP com suporte a `starttls`, `tls` e `none`, usado para testar conexão SMTP e enviar cópia simultânea por e-mail quando o cliente possui endereço válido.

## Responsabilidades
- Autenticar em servidor SMTP externo (`AUTH LOGIN` quando usuário e senha são fornecidos).
- Testar conectividade SMTP a partir das configurações salvas ou informadas na requisição.
- Validar e-mail do cliente antes do envio e enviar mensagem UTF-8 em texto plano.

## Regras de Negócio
- `resolveActiveEmailProvider(db)` retorna `SmtpEmailProvider` apenas se `smtp_enabled === true`, `smtp_host` e `smtp_from` estiverem preenchidos; caso contrário retorna `null`. 🟢
- Se o cliente não tiver `email` ou não casar com `EMAIL_REGEX`, retorna `{ ok: false, channel: 'email_smtp', error }` sem abrir conexão SMTP. 🟢
- Modos de segurança suportados: `starttls` (padrão, porta 587), `tls` e `none`. 🟢
- Timeout padrão de conexão/STARTTLS: `10000 ms`. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Testar conexão SMTP | Should | `POST /api/settings/test-smtp` retorna `{ ok, message }` |
| RF-02 | Enviar e-mail transacional em UTF-8 | Should | `SmtpEmailProvider.send` valida destinatário, autentica e envia `text/plain; charset=UTF-8` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Performance | Timeout de 10s para conexão e STARTTLS | `src/services/smtp.js:106-120,134` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado um cliente sem e-mail cadastrado
Quando SmtpEmailProvider.send é chamado
Então retorna { ok: false, channel: "email_smtp", error: "Cliente sem e-mail cadastrado." } sem conectar ao servidor SMTP

Dado configurações SMTP válidas com STARTTLS
Quando POST /api/settings/test-smtp é chamado
Então autentica no servidor e retorna { ok: true }
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02 | Should | Canal secundário opcional habilitado via configurações |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/smtp.js` | `SmtpEmailProvider`, `resolveActiveEmailProvider` | 🟢 |
| `src/server.js` | `POST /api/settings/test-smtp` | 🟢 |
