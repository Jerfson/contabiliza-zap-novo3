# Investigation: Alertas de Certificado A1

- `src/services/dispatcher.js` já implementa `getDashboardStats(db)` e `sendAdHoc(...)`. Podemos estender `getDashboardStats(db, { days = 30, referenceDate })` retornando `certAlertsCount` e `certAlerts` sem quebrar consumidores existentes.
- `src/db.js` já possui `seedDefaultTemplates(db)` que só roda quando `templates` está vazia. Para bancos já existentes, podemos adicionar `ensureRenewalTemplate(db)` verificando se já existe algum template de renovação por título.
