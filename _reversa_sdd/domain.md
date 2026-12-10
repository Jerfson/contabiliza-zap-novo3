# Domínio e Regras de Negócio — balcão (ContabilizaZap)

> Gerado pelo **Detective** (Reversa) em 2026-11-27 (`doc_level: essencial`).
> Escala de confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Arqueologia Git
- Único commit registrado: `dd8afca feat: estrutura inicial do ContabilizaZap` — 🟢 CONFIRMADO.
- Evoluções subsequentes (importação CSV, Certificado A1, Evolution API, autenticação, filtros de histórico, SMTP e auto-alertas A1) foram entregues sobre o repositório sem commits intermediários (`_reversa_forward/` `001` a `009`) — 🟡 INFERIDO.

---

## Glossário de Domínio

| Termo | Definição | Confiança |
|---|---|---|
| **Cliente** | Empresa ou pessoa física atendida pelo escritório contábil, identificada por WhatsApp único (`55 + DDD + número`), podendo ter e-mail, CNPJ/CPF, validade de Certificado A1 e tags | 🟢 |
| **Competência** | Mês/ano de referência fiscal/contábil (`YYYY-MM` no banco; `MM/YYYY` nas mensagens) | 🟢 |
| **Template** | Modelo de mensagem reutilizável com placeholders `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}` e `{{tipo}}`, categorizado em `maquininha`, `imposto` ou `aviso` | 🟢 |
| **Regra Automática** | Agendamento mensal recorrente (`day_of_month` entre 1 e 28) que vincula um template a um segmento opcional de clientes (`target_tag`) | 🟢 |
| **Aviso Avulso (`ad-hoc`)** | Disparo manual imediato para clientes selecionados ou filtrados por tag | 🟢 |
| **Certificado Digital A1** | Arquivo `.pfx`/`.p12` (PKCS#12) do cliente cuja validade (`cert_valid_until`) gera alertas preventivos por marcos (`30, 15, 7, 0` dias) ou quando vencido | 🟢 |
| **Log de Disparo (`dispatch_logs`)** | Registro auditável de cada tentativa de envio (`whatsapp_local`, `evolution_api` ou `email_smtp`) com status `agendado`, `enviado` ou `falhou` | 🟢 |

---

## Regras de Negócio Implícitas e Explícitas

1. **Normalização e unicidade de WhatsApp (🟢):** Números com 10 ou 11 dígitos recebem prefixo `55`; fora da faixa de 10 a 15 dígitos são rejeitados (`400`). O número normalizado é único na tabela `clients` (`409` em duplicidade).
2. **Preservação de histórico ao excluir cliente (🟢):** Clientes que já possuem registros em `dispatch_logs` nunca são apagados fisicamente — são apenas inativados (`active = 0`).
3. **Proteção de template em uso (🟢):** Um template referenciado por qualquer `reminder_rule` não pode ser excluído (`409`).
4. **Dia útil seguro para recorrência mensal (🟢):** Regras automáticas só aceitam `day_of_month` entre `1` e `28`, evitando falhas em meses curtos como fevereiro.
5. **Idempotência de disparo por competência (🟢):** Uma regra automática não reenvia para o mesmo `(rule_id, client_id, competence)` se já houver log com `status = 'enviado'`.
6. **Idempotência de alertas de Certificado A1 (🟢):** Cada marco (`30`, `15`, `7`, `0` ou `expired`) é registrado em `cert_alert_dispatches` por `(client_id, cert_valid_until, milestone)` para evitar spam ao renovar ou reprocessar.
7. **Segurança e privacidade de Certificado A1 (🟢):** Arquivos `.pfx`/`.p12` (máx. 1 MB) e suas senhas são processados apenas em memória e nunca persistidos no banco ou disco.
8. **Envio simultâneo de e-mail como canal secundário (🟢):** Quando SMTP está habilitado e configurado, cada disparo de WhatsApp (regra, avulso ou certificado) também dispara e-mail e registra um log próprio (`email_smtp`).
9. **Fallback automático de provedor WhatsApp (🟢):** Se `provider_mode === 'evolution'` estiver incompleto (sem URL, instância ou API Key), o sistema cai automaticamente para `LocalWhatsappProvider` (link `wa.me`).
10. **Controle de acesso administrativo único (🟢):** Não há RBAC multi-usuário; existe apenas 1 conta administrativa (`auth_users`) com sessão em cookie `HttpOnly` (`24h`) e rate limit de 5 tentativas inválidas em 15 minutos (`429`).

## Lacunas Identificadas
- 🔴 **LACUNA:** Não há mecanismo de *retry* automático agendado para disparos que falharam (`status = 'falhou'`).
- 🔴 **LACUNA:** Não há autenticação CSRF explícita além de `SameSite=Lax` nos cookies de sessão.
