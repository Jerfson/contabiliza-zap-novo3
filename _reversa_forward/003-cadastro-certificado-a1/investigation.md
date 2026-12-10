# Investigation: Cadastro via Certificado Digital A1

> Identificador: `003-cadastro-certificado-a1`
> Data: `2026-11-23`

## Verificação de ambiente
- `openssl` não está disponível no PATH do Windows.
- `node:crypto.X509Certificate` lê certificados `.pem`/`.der`, mas não abre containers PKCS#12 (`.pfx`/`.p12`) protegidos por senha.
- **Solução escolhida:** `node-forge` (pure JS) resolve PKCS#12, X.509 e ainda permite gerar `.pfx` de teste dinamicamente dentro de `tests/certificate.test.js` sem precisar commitar chaves binárias!
