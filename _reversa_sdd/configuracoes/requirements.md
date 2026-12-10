# Configurações

> Especificação funcional da unit `configuracoes` extraída de `src/services/settings.js` e `src/server.js`.

## Visão Geral
Centraliza a leitura e atualização das configurações operacionais do sistema (provedor WhatsApp/Evolution API, servidor SMTP e alertas automáticos de Certificado A1) com mascaramento de segredos na API pública.

## Responsabilidades
- Ler configurações brutas (`getRawSettings`) para uso interno dos provedores e do disparador.
- Expor configurações seguras (`getPublicSettings`) mascarando `evolution_api_key` e `smtp_password`.
- Validar e persistir atualizações (`updateSettings`) preservando segredos existentes quando enviados vazios.

## Regras de Negócio
- `provider_mode` aceita apenas `'local'` (padrão) ou `'evolution'` (`400`). 🟢
- `smtp_port` deve ser inteiro entre `1` e `65535` (padrão `587`); `smtp_secure` aceita `'starttls'`, `'tls'` ou `'none'`. 🟢
- `cert_auto_milestones` aceita lista ou string separada por vírgulas de inteiros entre `0` e `365` (padrão `[30, 15, 7, 0]`), deduplicados e ordenados de forma decrescente. 🟢
- `getPublicSettings` nunca retorna `evolution_api_key` nem `smtp_password` em claro; retorna flags `has_*` e `*_masked: '••••••••'`. 🟢
- No `PUT /api/settings`, se `evolution_api_key` ou `smtp_password` vierem vazios/omitidos, o valor salvo anteriormente é mantido. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|---|---|---|---|
| RF-01 | Consultar configurações públicas | Must | `GET /api/settings` retorna configurações com segredos mascarados |
| RF-02 | Atualizar configurações preservando segredos | Must | `PUT /api/settings` valida campos, faz upsert em `app_settings` e preserva segredos vazios |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|---|---|---|---|
| Segurança | Mascaramento de credenciais na API pública | `src/services/settings.js:50-69` | 🟢 |

## Critérios de Aceitação

```gherkin
Dado que evolution_api_key e smtp_password já estão salvos
Quando o cliente envia PUT /api/settings alterando apenas evolution_instance com segredos vazios
Então evolution_instance é atualizado e os segredos anteriores permanecem preservados
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|---|---|---|
| RF-01, RF-02 | Must | Configura os canais de envio e alertas automáticos |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---|---|---|
| `src/services/settings.js` | `parseCertMilestones`, `getRawSettings`, `getPublicSettings`, `updateSettings` | 🟢 |
| `src/server.js` | Rotas `GET/PUT /api/settings` | 🟢 |
| `src/db.js` | Tabela `app_settings` | 🟢 |
