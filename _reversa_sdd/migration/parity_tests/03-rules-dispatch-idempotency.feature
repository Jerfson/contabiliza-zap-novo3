# spec-id: parity-03-rules-dispatch-idempotency
# origem: _reversa_sdd/disparador/requirements.md, _reversa_sdd/templates/requirements.md

@paridade @critico @idempotencia
Funcionalidade: Regras Mensais, Disparos e Alertas de Certificado A1

  Cenário: Idempotência na execução de regras da competência
    Dado uma regra ativa para o dia 10 e um cliente ativo elegível
    Quando POST /api/dispatch/run-rules é executado duas vezes para a mesma competência
    Então a primeira execução envia 1 mensagem e a segunda pula 1 (sent=0, skipped=1)

  Cenário: Idempotência nos marcos de Certificado A1
    Dado cert_auto_enabled = true e um cliente vencendo exatamente no marco de 15 dias
    Quando process_certificate_alerts roda duas vezes na mesma data de referência
    Então apenas 1 envio é realizado e o marco fica registrado em cert_alert_dispatches
