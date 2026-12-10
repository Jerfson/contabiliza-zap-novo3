# Importação CSV

> Especificação funcional da unit `importacao-csv` extraída de `src/services/csv-import.js` e `src/server.js`.

## Visão Geral
Permite importar clientes em lote a partir de planilhas CSV com pré-visualização linha a linha (`valid`, `duplicate`, `invalid`), download de modelo e gravação transacional apenas dos registros válidos.

## Responsabilidades
- Fornecer arquivo CSV de exemplo para download (`modelo-clientes.csv`).
- Validar tamanho máximo, quantidade de linhas, cabeçalhos obrigatórios e delimitador (`,` ou `;`).
- Classificar cada linha em `valid`, `duplicate` (já no banco ou repetida no CSV) ou `invalid`.
- Persistir apenas linhas `valid` em transação atômica.

## Regras de Negócio
- Tamanho máximo do CSV: `2 MB` (`MAX_BYTES`); máximo de `2000` linhas de dados (`MAX_ROWS`). 🟢
- Cabeçalhos aceitam aliases sem acento (ex: `nome`/`cliente`/`name`, `empresa`/`razao_social`, `whatsapp`/`telefone`/`celular`/`fone`, `email`, `tags`/`categorias`), sendo `name` e `whatsapp` obrigatórios. 🟢
- Delimitador é detectado automaticamente comparando ocorrências de `;` e `,` na linha de cabeçalho. 🟢
- Linhas inválidas ou duplicadas nunca abortam a importação das linhas válidas no commit. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Baixar modelo CSV | Should | `GET /api/clients/import/template` retorna CSV UTF-8 com `Content-Disposition: attachment` |
| RF-02 | Pré-visualizar importação CSV | Must | `POST /api/clients/import/preview` retorna `{ delimiter, summary, rows }` |
| RF-03 | Confirmar importação em transação | Must | `POST /api/clients/import/commit` insere apenas `valid` e retorna `{ imported, skipped, summary }` |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Performance / Limite | Limite de 2 MB e 2000 linhas por envio | `src/services/csv-import.js:3-4,85-99` | 🟢 |
| Integridade | Transação SQLite (`BEGIN`/`COMMIT`/`ROLLBACK`) no commit | `src/services/csv-import.js:191-201` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado um CSV separado por ";" com 1 linha válida, 1 duplicada e 1 sem WhatsApp
Quando o usuário envia POST /api/clients/import/preview
Então summary retorna { total: 3, valid: 1, duplicate: 1, invalid: 1 }

Dado o mesmo CSV enviado para POST /api/clients/import/commit
Quando o commit executa
Então apenas 1 cliente é inserido em clients e retorna { imported: 1, skipped: 2 }
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-02, RF-03 | Must | Fluxo principal de onboarding em massa de clientes |
| RF-01 | Should | Facilita preenchimento sem erro pelo contador |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/csv-import.js` | `CSV_TEMPLATE_SAMPLE`, `previewClientsCsv`, `commitClientsCsv` | 🟢 |
| `src/server.js` | Rotas `/api/clients/import/{template,preview,commit}` | 🟢 |
