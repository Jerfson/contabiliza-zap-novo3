# Requirements: Intervalo Aleatório em Envios em Lote na Evolution API

> Identificador: `015-delay-lote-evolution-api`
> Data: `2026-11-27`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Adicionar um intervalo aleatório entre `8` e `15` segundos entre mensagens consecutivas ao disparar lotes pela integração de WhatsApp ativa (Evolution API), tanto nas regras automáticas quanto nos avisos avulsos. O objetivo é reduzir o risco de bloqueio ou restrição do número ao enviar para dezenas de clientes (ex.: 60 clientes), sem atrasar o modo local (`wa.me`) nem a suíte de testes.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/architecture.md#Integrações Externas` | Integração Evolution API v2 (`POST /message/sendText/{instance}`) com fallback `LocalWhatsappProvider` | 🟢 |
| `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas` | Regras de disparo automático por competência e aviso avulso | 🟢 |
| `_reversa_sdd/addenda/014-horario-regras-automacoes.md#Resumo da entrega` | Agendador verifica regras a cada 60s respeitando dia e horário | 🟢 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Contador / Operador | Enviar lembretes mensais para ~60 clientes sem acionar bloqueio anti-spam no WhatsApp | No dia 04/12, a regra dispara a 1ª mensagem imediatamente e aguarda entre `8` e `15` segundos antes de cada envio seguinte |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Em disparos em lote (regras automáticas e avisos avulsos), a primeira mensagem é enviada imediatamente e cada envio subsequente pela integração Evolution API aguarda um intervalo aleatório entre `8` e `15` segundos. 🟢
   - Origem no legado: `_reversa_sdd/domain.md#Regras de Negócio Implícitas e Explícitas`
   - Tipo: nova
2. **RN-02:** O intervalo de espera aplica-se apenas à integração remota Evolution API em execução real, não afetando o modo local (`wa.me`) nem execuções com cliente simulado/injetado em testes. 🟢
   - Origem no legado: `_reversa_sdd/architecture.md#Integrações Externas`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | Aplicar pausa aleatória de `8` a `15` segundos antes do 2º envio em diante em lotes de regras automáticas via Evolution API | Must | 1º envio sem pausa (`0s`); do 2º em diante há espera entre `8.0s` e `15.0s` | 🟢 |
| RF-02 | Aplicar a mesma pausa aleatória de `8` a `15` segundos em lotes de avisos avulsos via Evolution API | Must | Lote avulso com `N > 1` clientes aplica espera entre `8.0s` e `15.0s` a partir do 2º cliente | 🟢 |
| RF-03 | Não aplicar espera quando o provedor for local (`wa.me`) ou quando estiver em modo de teste simulado | Must | Provedor local e testes existentes executam com `0s` de espera adicional | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Para 60 clientes, o lote completo leva ~11 minutos em média em segundo plano sem bloquear o servidor | Espera assíncrona não bloqueia requisições HTTP de outros usuários na interface | 🟢 |
| Confiabilidade | Falha em um envio do lote não interrompe o restante nem remove a pausa antes do próximo cliente | Mantém resiliência já existente no disparador | 🟢 |

## 7. Critérios de Aceitação

```gherkin
Cenário: Disparo em lote pela Evolution API aplica intervalo de 8 a 15 segundos
  Dado que há múltiplos clientes elegíveis e o provedor ativo é a Evolution API em produção
  Quando um lote de regra automática ou aviso avulso é processado
  Então o primeiro cliente é enviado sem espera
  E cada cliente seguinte aguarda entre 8 e 15 segundos antes do envio

Cenário: Provedor local não sofre atraso em lote
  Dado que o provedor ativo é o modo local (wa.me)
  Quando um lote é processado para múltiplos clientes
  Então nenhuma pausa entre mensagens é aplicada
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Protege o número do escritório nos disparos mensais automáticos |
| RF-02 | Must | Protege também disparos manuais em lote na aba Aviso Avulso |
| RF-03 | Must | Evita lentidão desnecessária no modo local e na suíte de testes |

## 9. Esclarecimentos

> Nenhuma sessão de dúvidas registrada ainda. Rode `/reversa-clarify` quando houver `[DÚVIDA]` pendente.

## 10. Lacunas

Nenhuma lacuna aberta.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-11-27 | Versão inicial gerada por `/reversa-requirements` | reversa |
