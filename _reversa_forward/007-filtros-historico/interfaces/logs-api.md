# Interface HTTP: `GET /api/logs`

## Query Parameters (todos opcionais)
- `clientId`: inteiro (ID do cliente)
- `category`: `'maquininha' | 'imposto' | 'aviso'`
- `status`: `'agendado' | 'enviado' | 'falhou'`
- `competence`: string `YYYY-MM`
- `from`: string `YYYY-MM-DD` (início inclusivo sobre `sent_at`)
- `to`: string `YYYY-MM-DD` (fim inclusivo sobre `sent_at`)
- `limit`: inteiro (padrão `100`)

## Resposta
- **200 OK:** Array de logs com `client_name`, `client_company`, `client_whatsapp` e `whatsapp_link`, ordenados do mais recente para o mais antigo (`l.id DESC`).
- **401 Unauthorized:** quando sem sessão autenticada.
