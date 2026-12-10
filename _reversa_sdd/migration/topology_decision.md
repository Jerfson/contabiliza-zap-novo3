---
schemaVersion: 1
generatedAt: "2026-11-27T10:11:00-03:00"
reversa:
  version: "1.3.6"
  kind: topology_decision
  producedBy: designer
---

# Topology Decision

> Decisão consciente sobre como organizar o sistema novo: preservar a topologia do legado, adotar uma topologia moderna ou aplicar um híbrido.
> Este artefato é leitura obrigatória do próprio Designer (para decompor bounded contexts) e do agente de codificação (para criar a árvore de pastas).

## Topologia do legado detectada
- **Padrão organizacional**: Package-by-layer simples (`src/server.js` + `src/db.js` + `src/services/*.js`)
- **Confiança**: 🟢 CONFIRMADO
- **Evidências**:
  - Inventário em `_reversa_sdd/inventory.md` mostra todos os serviços em arquivos planos dentro de `src/services/` e roteamento único em `src/server.js`.
  - Arquitetura em `_reversa_sdd/architecture.md` confirma monólito em camadas simples sobre SQLite.
- **Mapa da árvore legada**:
  ```text
  src/
  ├── db.js
  ├── server.js        # roteador monolítico + estáticos + scheduler
  └── services/        # 9 arquivos planos por capacidade
      ├── auth.js
      ├── certificate.js
      ├── clients.js
      ├── csv-import.js
      ├── dispatcher.js
      ├── provider.js
      ├── settings.js
      ├── smtp.js
      └── templates.js
  ```

## Diagnóstico estrutural
- **Acoplamento**: Médio — `src/server.js` concentra todas as rotas e conhece todos os serviços; `clients.js` exporta `AppError` usado por quase todos os outros serviços.
- **Coesão por módulo**: Alta nos serviços (`csv-import`, `certificate`, `templates`), média em `dispatcher.js` (~700 linhas acumulando regras, avulso, logs, dashboard e alertas A1).
- **Módulos órfãos / mortos**: Nenhum.
- **Camadas redundantes**: Nenhuma.
- **Violações de fronteira**: `AppError` definido em `clients.js` e importado por `auth.js`, `settings.js`, `templates.js`, `certificate.js`.
- **Mistura de paradigmas/estilos**: Majoritariamente procedural com classes pontuais para provedores (`provider.js`, `smtp.js`).
- **Avaliação geral**: **Parcialmente problemática** — funcional para o tamanho atual, porém `server.js` monolítico e `dispatcher.js` sobrecarregado dificultam evolução para agentes de IA.

## Topologia moderna proposta
- **Padrão**: **Modularização por Capability / Layered FastAPI** (`routers/` + `schemas/` + `services/` + `workers/` + `core/`)
- **Justificativa**: Alinha-se ao paradigma híbrido escolhido (`FastAPI + Pydantic + Depends()`), separa contratos HTTP (`routers/` + `schemas/`) das regras de domínio (`services/`), isola `AppError` em `core/errors.py` e deixa cada capability pronta para ser exposta como *tool* para futuros agentes de IA.
- **Ganhos concretos esperados**:
  - Cada serviço de domínio pode ser reutilizado diretamente por agentes de IA (LangGraph / PydanticAI) sem depender de HTTP.
  - Quebra do `dispatcher.js` monolítico em capacidades coesas (regras/disparos, alertas A1, logs/dashboard).
  - Testabilidade isolada por router e por serviço com `pytest`.
- **Custo / risco**:
  - Baixa curva de aprendizado; pequeno esforço inicial para definir schemas Pydantic separados dos routers.
- **Esboço da árvore proposta**:
  ```text
  app/
  ├── main.py              # factory FastAPI + estáticos (public/) + lifespan scheduler
  ├── core/
  │   ├── db.py            # SQLite + migrações + seed
  │   ├── deps.py          # Depends(get_db, require_session, get_provider...)
  │   └── errors.py        # AppError centralizado
  ├── schemas/             # Pydantic v2 (contratos HTTP e futuras tools de IA)
  ├── routers/             # APIRouter por domínio (auth, clients, templates, dispatch, settings)
  ├── services/            # Regras de negócio puras sobre SQLite
  └── agents/              # (reservado para futura camada de agentes inteligentes de IA)
  ```

## Opções apresentadas ao usuário
1. **Preservar topologia legada** (conservador)
   - Consequências: mantém `server.py` único e `services/` plano; perpetua acoplamento HTTP e `dispatcher.py` grande.
2. **Adotar topologia moderna proposta** (transformacional)
   - Consequências: separa `core/`, `schemas/`, `routers/`, `services/` e reserva `agents/`; máxima clareza para FastAPI e agentes de IA.
3. **Híbrido** (equilibrado)
   - Consequências: separa `routers/` e `schemas/` na borda HTTP, mas mantém `services/` enxuto e direto sobre SQLite (sem camada separada de repositórios/ORM).

## Decisão do usuário
- **Escolha**: 2 (Adotar topologia moderna proposta)
- **Justificativa do usuário**: Separa claramente contratos Pydantic (`schemas/`), rotas (`routers/`), infraestrutura (`core/`), serviços enxutos (`services/`) e reserva `agents/` para os futuros agentes inteligentes de IA.
- **Decidido em**: "2026-11-27T10:12:35-03:00"

## Mapeamento legado → novo
| Módulo / pasta legada | Bounded context novo | Tipo | Observações |
|---|---|---|---|
| `src/server.js` | `app/main.py` + `app/routers/*` + `app/core/deps.py` | dividido | Quebra roteador monolítico por contexto |
| `src/db.js` | `app/core/db.py` | preservado | Mantém schema SQLite compatível |
| `src/services/auth.js` | Contexto `Identidade e Acesso` (`auth`) | preservado | Com `AppError` movido para `core/errors.py` |
| `src/services/clients.js` + `csv-import.js` + `certificate.js` | Contexto `Gestão de Clientes e Certificados` | fundido | Agrupados por coesão sobre a entidade `Client` |
| `src/services/templates.js` + `dispatcher.js` | Contexto `Mensageria e Disparos` | dividido/reorganizado | Templates, Regras/Avulso, Alertas A1 e Logs/Dashboard |
| `src/services/provider.js` + `smtp.js` + `settings.js` | Contexto `Canais e Configurações` | agrupado | Adaptadores externos + configuração |

## Implicações pendentes para próximos passos do Designer
| Etapa do Designer | Implicação | Como honrar |
|---|---|---|
| Bounded contexts | Não repetir nomes de arquivos 1-para-1 | Agrupar nos 4 contextos de negócio acima |
| target_architecture | Preparar borda para futuros agentes de IA | Expor `services/` desacoplados de HTTP + `schemas/` Pydantic |
| target_domain_model | Centralizar `AppError` | Remover dependência cruzada de `clients` |
| target_data_model | Manter compatibilidade com `balcao.sqlite` | Preservar tabelas e índices existentes |
