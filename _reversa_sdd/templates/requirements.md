# Templates

> Especificação funcional da unit `templates` extraída de `src/services/templates.js`, `src/db.js` e `src/server.js`.

## Visão Geral
Gerencia os modelos de mensagens usados nos lembretes automáticos, avisos avulsos e alertas de renovação de Certificado A1, além da renderização determinística de variáveis `{{chave}}`.

## Responsabilidades
- Realizar seed inicial de 3 templates padrão + 1 template de `Renovação de Certificado A1`.
- Listar, criar, atualizar e excluir templates por categoria (`maquininha`, `imposto`, `aviso`).
- Renderizar placeholders `{{nome}}`, `{{empresa}}`, `{{competencia}}`, `{{vencimento}}` e `{{tipo}}` com preview e detecção de variáveis desconhecidas.

## Regras de Negócio
- Categorias permitidas: `maquininha`, `imposto`, `aviso` (`400` para outras). 🟢
- `title` e `body` são obrigatórios (`400`). 🟢
- Variáveis suportadas na interpolação: `nome`, `empresa`, `competencia`, `vencimento`, `tipo` (case-insensitive na chave). 🟢
- Variáveis desconhecidas são mantidas intactas no texto e listadas em `unknownVars`. 🟢
- Exclusão de template vinculado a qualquer regra em `reminder_rules` é bloqueada (`409`). 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Listar templates (com filtro opcional por categoria) | Must | `GET /api/templates?category=` retorna lista ordenada |
| RF-02 | Criar e editar templates | Must | `POST /api/templates` (`201`) e `PUT /api/templates/:id` (`200`) |
| RF-03 | Pré-visualizar renderização de template | Must | `POST /api/templates/preview` retorna `{ text, unknownVars }` |
| RF-04 | Excluir template sem vínculo com regras | Should | `DELETE /api/templates/:id` retorna `200` ou `409` se em uso |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Segurança | Interpolação por regex sem `eval` ou execução de código | `src/services/templates.js:12-37` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado um corpo "Olá {{nome}} da {{empresa}} ({{invalida}})"
Quando é enviado POST /api/templates/preview com nome="João" e empresa="Loja X"
Então text é "Olá João da Loja X ({{invalida}})" e unknownVars é ["invalida"]

Dado um template vinculado a uma regra em reminder_rules
Quando é enviado DELETE /api/templates/:id
Então retorna HTTP 409 impedindo a exclusão
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02, RF-03 | Must | Base para todo disparo de mensagens |
| RF-04 | Should | Gestão de ciclo de vida com proteção referencial |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/templates.js` | `renderTemplate`, `listTemplates`, `getTemplateById`, `createTemplate`, `updateTemplate`, `deleteTemplate` | 🟢 |
| `src/db.js` | `seedDefaultTemplates`, `ensureRenewalTemplate` | 🟢 |
| `src/server.js` | Rotas `/api/templates*` | 🟢 |
