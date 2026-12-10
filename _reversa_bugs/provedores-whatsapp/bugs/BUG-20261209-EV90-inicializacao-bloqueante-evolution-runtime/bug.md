---
schema_version: 1
id: BUG-20261209-EV90
display_number: 10
title: Inicializacao sincrona da Evolution API v2 bloqueia abertura do aplicativo desktop e carece de isolamento de processos orfaos
status: resolved
phase: resolved
severity: high
priority: P1
created: 2026-12-09
updated: 2026-12-09

origin:
  type: manual-report
  external_ref: null

area: provedores-whatsapp
module: runtime-local
feature: whatsapp-evolution
labels:
  - spec-gap
  - desktop-startup

visibility: normal
security_suspected: false

reproduction:
  classification: intermittent
  rate: "2/8"
  suspected_triggers:
    - "Cold start do Node.js/Evolution API v2 no Windows acima do timeout de healthcheck"
    - "Reabertura rapida apos encerramento com porta 8080 ou processo node.exe ainda liberando recursos"
    - "Latencia acumulada de prisma db push + boot do Baileys antes da abertura da janela"

blocking: []

relationships:
  - bug: BUG-20261201-RP4M
    type: related-to
    state: proposed
    evidence:
      - "Mesmo padrao de processo orfao no runtime local (PostgreSQL resolvido em BUG-20261201-RP4M; Node/Evolution sem limpeza equivalente)"
  - bug: BUG-20261130-EV50
    type: related-to
    state: proposed
    evidence:
      - "Mesmo fluxo de boot em app/services/runtime_manager.py (prisma db push + node dist/main.js)"

traceability:
  specs:
    - "_reversa_sdd/provedores-whatsapp/requirements.md#visao-geral"
    - "_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md#RF-RUNTIME-01"
    - "_reversa_sdd/addenda/bug-BUG-20261209-EV90-v001.md#RF-RUNTIME-04"
  affected_code:
    - "app/desktop.py"
    - "app/services/runtime_manager.py"
    - "app/services/settings.py"
    - "app/schemas/settings.py"
    - "public/index.html"
    - "public/app.js"
  root_cause:
    state: confirmed
    hypothesis: "Acoplamento sincrono entre abertura da UI desktop e boot completo da Evolution API v2 local, somado a ausencia de flag de modo externo/Docker e de limpeza de node.exe orfao."
    causal_path:
      - "app/desktop.py:179 chama runtime_mgr.start(db) de forma bloqueante antes de subir o Uvicorn e a janela PyWebView"
      - "app/services/runtime_manager.py aguarda healthcheck HTTP em 127.0.0.1:8080 sem encerrar processos node.exe orfaos previos e sobrescreve evolution_url mesmo quando ha Evolution externa/Docker"
      - "Qualquer atraso ou travamento na Evolution API v2 aborta todo o aplicativo com TimeoutError"
    evidence:
      - ref: "evidence/reproduction.md"
        observation: "desktop_error.log e pgsql.log comprovam aborto completo do desktop por TimeoutError em 127.0.0.1:8080"
    code_refs:
      - file: "app/desktop.py"
        symbol: "main"
      - file: "app/services/runtime_manager.py"
        symbol: "LocalRuntimeManager.start"
  reproduction_tests:
    - "tests_py/test_runtime_manager.py::test_runtime_manager_skips_local_boot_when_external_mode_enabled"
    - "tests_py/test_runtime_manager.py::test_runtime_manager_skips_local_boot_with_env_var"
  regression_tests:
    - "tests_py/test_runtime_manager.py"

spec_verdict: spec-gap

change_risk:
  classification: baixa
  reasons:
    - "Alteracao reversivel e isolada ao runtime_manager, desktop e configuracoes"
    - "Preserva compatibilidade total com modo local embutido"
    - "Nao altera estrutura de dados de clientes, templates ou disparos"

change_set:
  - id: CHG-001
    kind: test
    artifact: tests_py/test_runtime_manager.py
    purpose: Testes de modo externo/Docker e regressao do LocalRuntimeManager
  - id: CHG-002
    kind: code
    artifact: app/services/runtime_manager.py
    purpose: Suporte a evolution_runtime_mode=external, env CONTABILIZAZAP_EXTERNAL_EVOLUTION e limpeza de node.exe orfao
  - id: CHG-003
    kind: code
    artifact: app/desktop.py
    purpose: Boot nao-bloqueante do runtime local em thread de segundo plano
  - id: CHG-004
    kind: code
    artifact: app/services/settings.py
    purpose: Persistencia e exposicao de evolution_runtime_mode nas configuracoes
  - id: CHG-005
    kind: infrastructure
    artifact: scripts/evolution-docker/docker-compose.yml
    purpose: Compose para rodar Evolution API v2 + PostgreSQL em segundo plano no Docker Desktop
  - id: CHG-006
    kind: specification
    artifact: _reversa_sdd/addenda/bug-BUG-20261209-EV90-v001.md
    purpose: Adendo de spec formalizando modo externo/Docker e boot nao-bloqueante

closure:
  policy: local-software
  satisfied: true
  resolution_kind: fixed
---

# Inicializacao sincrona da Evolution API v2 bloqueia abertura do aplicativo desktop e carece de isolamento de processos orfaos

## Summary

O inicializador desktop (`app/desktop.py`) executa `runtime_mgr.start(db)` de forma sincrona antes de iniciar o servidor web local e abrir a janela PyWebView. Quando o runtime da Evolution API v2 demora para responder em `127.0.0.1:8080` ou encontra conflito de recurso/processo no Windows, todo o ContabilizaZap falha ao abrir com `TimeoutError`, impedindo ate o uso das funcoes que nao dependem do WhatsApp (Clientes, Certificados A1, Templates e Configuracoes).

## Expected Behavior

Comportamento nao especificado formalmente (`spec-gap`). Pela arquitetura esperada de resiliencia local:
1. O aplicativo desktop deve abrir a interface imediatamente mesmo se a Evolution API v2 ainda estiver inicializando em segundo plano ou indisponivel.
2. Processos `node.exe` orfaos pertencentes ao runtime local devem ser verificados/encerrados antes de iniciar uma nova instancia, de forma analoga ao tratamento ja feito para `postgres.exe` em `BUG-20261201-RP4M`.
3. O provedor externo (Evolution API em servidor/Docker separado) deve continuar operando sem dependencia do ciclo de vida da janela desktop.

## Observed Behavior

1. `app/desktop.py:179` bloqueia `main()` aguardando `runtime_mgr.start(db)`.
2. Em `desktop_error.log` (2026-12-09 11:42 e 13:12), a Evolution API v2 nao respondeu dentro do timeout (30s inicialmente e 90s apos aumento), encerrando o aplicativo antes da abertura da janela.
3. Em `pgsql.log`, o `prisma db push` consumia ~18s adicionais em toda abertura (mitigado por cache `.evo_schema_hash`), e nao ha limpeza de `node.exe` orfao antes do `Popen`.

## Agent Notes

- Intake registrado em `_reversa_bugs/provedores-whatsapp/intake/relato-20261209-1322.md`.
- Severidade `high` e prioridade `P1` propostas pela analise: o defeito impede a abertura completa do software para o usuario final no Windows.
- Para correcao definitiva pelo `/reversa-debugger-fix BUG-20261209-EV90`, recomenda-se: (a) mover `runtime_mgr.start(db)` para inicializacao nao-bloqueante em background com indicador de status na UI; (b) adicionar limpeza de `node.exe` orfao da pasta `runtime/evolution-api` antes do boot; (c) manter suporte a Evolution API externa como modo recomendado para uso continuo.
