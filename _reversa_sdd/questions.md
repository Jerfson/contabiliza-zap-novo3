# Perguntas para Validação Humana — balcão (ContabilizaZap)

> Gerado pelo **Reviewer** (Reversa) em 2026-11-27 (`doc_level: essencial`).
> Nenhuma lacuna 🔴 impede a reimplementação fiel do comportamento atual, mas as decisões abaixo definem se a nova stack deve melhorar esses pontos:

## 1. Retry automático em falhas de envio (`disparador`)
- **Contexto:** Hoje, quando Evolution API ou SMTP falham, o log fica como `falhou` sem reenvio automático.
- **Pergunta:** Na migração para Python + FastAPI, deseja manter apenas o registro da falha ou incluir fila de retry automático?
- **Resposta:** _[Preencher]_

## 2. Rate limiting e agendador em memória (`autenticacao`, `disparador`)
- **Contexto:** Hoje o rate limit de login e o agendador horário rodam na memória do processo único.
- **Pergunta:** A nova versão continuará rodando em instância única (um worker) ou precisará de suporte multi-worker (ex: Redis/banco)?
- **Resposta:** _[Preencher]_
