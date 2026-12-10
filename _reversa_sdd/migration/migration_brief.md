---
schemaVersion: 1
generatedAt: "2026-11-27T10:04:20-03:00"
reversa:
  version: "1.3.6"
  kind: migration_brief
  producedBy: orchestrator
---

# Migration Brief

> Documento de critério de migração coletado em entrevista no início do `/reversa-migrate`.
> Consumido pelos seis agentes do Time de Migração. Não pergunta paradigma (responsabilidade do Paradigm Advisor) nem apetite (derivado em `paradigm_decision.md`).

## Objetivo da migração
Migrar o backend do sistema **ContabilizaZap (`balcão`)** de Node.js para **Python + FastAPI**, preparando uma base tipada e desacoplada para futura implementação de agentes inteligentes de IA na aplicação.

## Métricas de sucesso
- 100% de paridade funcional e de contratos HTTP nas rotas `/api/*` consumidas pelo frontend `public/`
- Suíte de testes automatizados equivalente passando em `pytest`
- Código original em Node.js (`src/`, `tests/`, `package.json`) mantido intacto durante a transição

## Restrições
- **Prazo**: Sem data fixa; transição incremental em paralelo ao sistema Node.js
- **Orçamento**: Projeto enxuto / desenvolvedor único (`jerf-dev`)
- **Técnicas**: Manter compatibilidade com o schema SQLite atual (`data/balcao.sqlite`), contratos JSON de `/api/*`, e parsing em memória de Certificado A1 (`.pfx`/`.p12`)
- **Operacionais**: Não quebrar o sistema original em produção local enquanto a versão Python é validada

## Fatores de risco conhecidos
- Parsing de Certificado Digital A1 (`.pfx`/`.p12` ICP-Brasil) na troca de `node-forge` para `cryptography`
- Fidelidade no envio SMTP (STARTTLS/TLS) e integração Evolution API v2
- Garantia de idempotência de disparos mensais e marcos de certificado A1

## Stakeholders
| Nome / papel | Responsabilidade na migração |
|---|---|
| `jerf-dev` (Dono do produto / Dev) | Aprovação de decisões arquiteturais, stack e validação final |

## Stack alvo
- **Linguagem**: Python 3.12+
- **Framework**: FastAPI + Pydantic v2 + Uvicorn
- **Banco**: SQLite (`data/balcao.sqlite` compatível, mantendo portabilidade futura)
- **Mensageria**: Nenhuma no momento (agendador periódico em processo; preparado para workers/agentes futuros)
- **Infra**: Execução local / servidor único (compatível com containerização futura)
- **Outros componentes relevantes**: `httpx` (Evolution API), `cryptography` (Certificado A1), `pytest` (testes); preparação para camada futura de agentes de IA (ex: LangGraph / PydanticAI)

## Escopo declarado
- **Incluído**: `autenticacao`, `clientes`, `importacao-csv`, `certificado-a1`, `templates`, `disparador`, `provedores-whatsapp`, `email-smtp`, `configuracoes` + servir arquivos estáticos de `public/`
- **Excluído**: Reescrita do frontend `public/` (mantido intacto e servido pelo FastAPI)

## Notas livres
O objetivo estratégico é que os serviços de domínio em Python fiquem bem isolados para serem expostos futuramente como ferramentas (*tools*) para agentes inteligentes de IA.
