---
schemaVersion: 1
generatedAt: "2026-11-27T10:10:00-03:00"
reversa:
  version: "1.3.6"
  kind: cutover_plan
  producedBy: strategist
---

# Cutover Plan

> Plano de virada para a estratégia **Parallel Build + Cutover Controlado**.

## Pré-requisitos
- [ ] Suíte `pytest` 100% aprovada cobrindo as 9 units e paridade de contratos `/api/*`
- [ ] Teste de fumaça manual no navegador com `public/` servido pelo FastAPI
- [ ] Backup de `data/balcao.sqlite` realizado antes da virada

## Janela de Cutover
- **Duração estimada:** 15 minutos
- **Janela recomendada:** Horário comercial fora de pico ou início do expediente (antes do ciclo horário de disparos)

## Passos de Execução
1. **Backup do banco** (`jerf-dev`, 2 min): copiar `data/balcao.sqlite` para `data/balcao.sqlite.bak`.
2. **Parar servidor Node.js** (`jerf-dev`, 1 min): encerrar `node src/server.js` garantindo zero conexões abertas no SQLite.
3. **Subir servidor Python + FastAPI** (`jerf-dev`, 2 min): executar `python -m app.main` (ou `uvicorn app.main:create_app --factory --host 0.0.0.0 --port 3000`).
4. **Smoke test em produção local** (`jerf-dev`, 5 min): verificar `/api/auth/status`, login com usuário existente, `/api/dashboard`, `/api/clients` e carregamento de `/`.
5. **Monitoramento inicial** (`jerf-dev`, 5 min): confirmar ausência de erros 500 e execução limpa do agendador.

## Critérios de Go / No-Go
- **GO:** Todos os testes `pytest` verdes + login funcionando com o banco existente + `/api/dashboard` retornando `200`.
- **NO-GO:** Qualquer erro de schema SQLite, falha de login com hash legado ou erro 500 em `/api/*`.

## Plano de Rollback (< 2 minutos)
1. Parar o processo Python (`Ctrl+C`).
2. Restaurar `data/balcao.sqlite.bak` caso tenha havido alteração indesejada.
3. Subir novamente `npm start` (`node src/server.js`).
