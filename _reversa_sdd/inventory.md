# Inventário do Sistema Legado — balcão (ContabilizaZap)

> Gerado pelo **Scout** (Reversa) em 2026-11-27.

## Visão Geral

- **Nome do projeto:** `balcão` (`contabilizazap` v1.0.0)
- **Descrição:** Sistema web simples para envio de lembretes automáticos e mensagens personalizadas para clientes de contabilidade.
- **Linguagem principal:** JavaScript (ESM — `"type": "module"`)
- **Runtime / Servidor:** Node.js nativo (`node:http`, `node:sqlite`, `node:crypto`, `node:net`, `node:tls`)
- **Gerenciador de pacotes:** `npm`
- **Total de arquivos mapeados:** 27 (excluindo `node_modules`, `.git`, `.reversa`, `_reversa_sdd`, `_reversa_forward`, `.agents`)

## Distribuição por Linguagem / Extensão

| Linguagem / Tipo | Extensões | Quantidade |
|---|---|---|
| JavaScript | `.js` | 19 |
| JSON | `.json` | 2 |
| Markdown | `.md` | 2 |
| HTML | `.html` | 1 |
| CSS | `.css` | 1 |
| CSV | `.csv` | 1 |
| SQLite | `.sqlite` | 1 |

## Estrutura de Pastas

```text
balcão/
├── AGENTS.md
├── README.md
├── package.json
├── package-lock.json
├── data/
│   ├── balcao.sqlite
│   └── clientes-teste.csv
├── public/
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── src/
│   ├── db.js
│   ├── server.js
│   └── services/
│       ├── auth.js
│       ├── certificate.js
│       ├── clients.js
│       ├── csv-import.js
│       ├── dispatcher.js
│       ├── provider.js
│       ├── settings.js
│       ├── smtp.js
│       └── templates.js
└── tests/
    ├── auth.test.js
    ├── cert-alerts.test.js
    ├── certificate.test.js
    ├── core.test.js
    ├── csv-import.test.js
    ├── evolution.test.js
    └── smtp.test.js
```

## Pontos de Entrada e Scripts

- **Entry point do servidor:** [src/server.js](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/src/server.js) (`createAppServer`, porta padrão `3000`, agendador periódico a cada 1h)
- **Inicialização do banco:** [src/db.js](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/src/db.js) (`openDatabase`)
- **Frontend SPA:** [public/index.html](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/public/index.html) + [public/app.js](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/public/app.js)
- **Scripts (`package.json`):**
  - `start`: `node src/server.js`
  - `test`: `node --test tests/*.test.js`
- **CI/CD e Docker:** Não encontrados.

## Banco de Dados (Visão Superficial)

- **Engine:** SQLite embarcado via `node:sqlite` (`DatabaseSync`)
- **Arquivo padrão:** `data/balcao.sqlite`
- **DDL e seed:** Definidos em [src/db.js](file:///C:/Users/jerfs/OneDrive/Área%20de%20Trabalho/balcão/src/db.js) (`clients`, `templates`, `reminder_rules`, `dispatch_logs`, `app_settings`, `auth_users`, `auth_sessions`, `cert_alert_dispatches`)

## Cobertura de Testes

- **Framework:** `node:test` (nativo do Node.js)
- **Arquivos de teste:** 7 (`auth.test.js`, `cert-alerts.test.js`, `certificate.test.js`, `core.test.js`, `csv-import.test.js`, `evolution.test.js`, `smtp.test.js`)

## Módulos Identificados

`server`, `db`, `auth`, `clients`, `templates`, `dispatcher`, `provider`, `smtp`, `settings`, `csv-import`, `certificate`, `frontend`
