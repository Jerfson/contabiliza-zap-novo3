# spec-id: parity-04-providers-settings
# origem: _reversa_sdd/provedores-whatsapp/requirements.md, _reversa_sdd/email-smtp/requirements.md, _reversa_sdd/configuracoes/requirements.md

@paridade
Funcionalidade: Provedores WhatsApp/SMTP e Preservação de Segredos

  Cenário: Mascaramento e preservação de segredos em /api/settings
    Dado que evolution_api_key e smtp_password foram salvos via PUT /api/settings
    Quando GET /api/settings é chamado
    Então retorna *_masked = "••••••••" sem expor os segredos em claro
    Quando PUT /api/settings atualiza outro campo enviando segredos vazios
    Então os segredos anteriores permanecem preservados

  Cenário: Fallback de provedor WhatsApp e envio SMTP
    Quando provider_mode="evolution" está sem API Key
    Então resolve_active_provider faz fallback para LocalWhatsappProvider
