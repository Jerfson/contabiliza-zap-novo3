# Requirements: Disparo Automático de Alertas de Certificado A1

> Identificador: `009-auto-alertas-certificado-a1`
> Data: `2026-11-23`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Automatizar o envio de lembretes de renovação de Certificado Digital A1 sem depender de clique manual no Dashboard, permitindo habilitar/configurar o disparo automático por janela de vencimento com garantia de idempotência para evitar mensagens repetidas ao mesmo cliente.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/reminder-dispatcher.md#6.1 Requisitos Principais` | Processador periódico de regras com idempotência e registro em `dispatch_logs` | 🟡 |
| `_reversa_sdd/addenda/008-canal-email-smtp.md#Impacto por artefato da extração` | Disparos automáticos utilizam WhatsApp ativo e E-mail SMTP simultaneamente quando habilitado | 🟢 |
| `_reversa_forward/004-alertas-certificado-a1/requirements.md#4` | Avaliação de clientes ativos com `cert_valid_until` preenchido e template `Renovação de Certificado A1` | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Analista Contábil | Garantir que nenhum cliente esqueça de renovar o Certificado A1 mesmo sem abrir o Dashboard diariamente | Ativa a automação de alertas de Certificado A1 e o processador periódico envia os avisos nos prazos configurados sem duplicidade |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Apenas clientes ativos (`active = true`) com `cert_valid_until` válida são elegíveis para o disparo automático de renovação de Certificado A1. 🟡
   - Origem no legado: `_reversa_forward/004-alertas-certificado-a1/requirements.md#4`
   - Tipo: alterada
2. **RN-02:** Cada disparo automático de Certificado A1 deve possuir chave de idempotência vinculada ao cliente, à data de validade (`cert_valid_until`) e à janela/etapa do alerta, garantindo que o mesmo marco não seja reenviado mais de uma vez para o mesmo certificado. 🟡
   - Tipo: nova
3. **RN-03:** Quando o cliente renovar o certificado e `cert_valid_until` for atualizada para uma nova data futura, os alertas automáticos do novo ciclo voltam a ser elegíveis normalmente. 🟡
   - Tipo: nova
4. **RN-04:** Os marcos de antecedência são configuráveis como lista de dias inteiros não negativos (padrão `30, 15, 7, 0`), disparando no máximo 1 vez por combinação `(client_id, cert_valid_until, milestone)`. 🟢
   - Tipo: nova
5. **RN-05:** Certificados já vencidos (`daysRemaining < 0`) recebem um único alerta automático no marco `expired`, com a mesma idempotência por `(client_id, cert_valid_until, 'expired')` para não repetir nos dias seguintes. 🟢
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O usuário deve poder ativar/desativar o disparo automático de alertas de Certificado A1 e configurar os marcos de antecedência em dias (padrão `30, 15, 7, 0`) na aba Automações, além de acionar manualmente o processamento imediato. | Must | Ao ativar a automação, salvar os marcos e acionar o processamento, clientes elegíveis no marco do dia ou vencidos recebem o lembrete usando o template `Renovação de Certificado A1`. | 🟢 |
| RF-02 | O processador automático periódico do servidor deve avaliar e disparar alertas de Certificado A1 em conjunto com as regras mensais, respeitando a idempotência por certificado e janela. | Must | Executar o processador duas vezes no mesmo dia para os mesmos clientes envia apenas na 1ª execução e ignora na 2ª. | 🟡 |
| RF-03 | O disparo automático de Certificado A1 deve utilizar o mesmo fluxo multicanal (WhatsApp ativo + E-mail SMTP quando habilitado) e registrar os envios no histórico. | Must | Com SMTP habilitado, o disparo automático registra log no canal WhatsApp e no canal `email_smtp`. | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Confiabilidade | Datas vazias ou malformadas em `cert_valid_until` não devem interromper o processamento dos demais clientes | `_reversa_forward/004-alertas-certificado-a1/requirements.md#6` | 🟡 |
| Desempenho | Avaliação e disparo de alertas automáticos em lote concluídos em menos de 2 segundos (em provedor local) | `_reversa_sdd/sdd/reminder-dispatcher.md#7` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Disparo automático idempotente de alerta de Certificado A1 (RF-01, RF-02)
  Dado que a automação de Certificado A1 está ativa e existe um cliente ativo com certificado vencendo dentro da janela configurada
  Quando o processador de alertas de certificado é executado duas vezes seguidas
  Então a primeira execução envia o lembrete com a data de vencimento interpolada e a segunda não gera novo envio duplicado

Cenário: Novo ciclo de alertas após renovação do certificado (RN-03)
  Dado um cliente que já recebeu alerta para o certificado com validade "2026-12-01"
  Quando o cadastro do cliente é atualizado com nova validade "2027-12-01" e entra na janela de alerta no próximo ano
  Então o sistema volta a disparar normalmente para o novo certificado
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 e RF-02 (Ativação, processamento automático e idempotência) | Must | Núcleo da automação de certificados |
| RF-03 (Integração multicanal WhatsApp + SMTP) | Must | Consistência com os demais disparos do sistema |

## 9. Esclarecimentos

### Sessão 2026-11-23

- **Q:** Quais marcos de antecedência devem disparar alertas automáticos de renovação de Certificado A1?
  **R:** Lista de dias configurável na interface (padrão `30, 15, 7, 0`), com no máximo 1 envio por marco para cada certificado.
- **Q:** E para certificados que já estiverem vencidos quando a automação rodar?
  **R:** Disparar um único alerta automático de "certificado vencido" (com idempotência para não repetir nos dias seguintes).

## 10. Lacunas

> Nenhuma lacuna pendente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-23 | Versão inicial gerada por `/reversa-requirements` | reversa |
| 2026-11-23 | Esclarecimento de marcos configuráveis e tratamento de vencidos via `/reversa-clarify` | reversa |
