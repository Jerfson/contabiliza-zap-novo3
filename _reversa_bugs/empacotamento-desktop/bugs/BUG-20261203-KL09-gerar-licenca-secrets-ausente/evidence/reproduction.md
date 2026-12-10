# Cápsula de Reprodução (BUG-20261203-KL09)

- **Data**: 2026-12-03
- **Sistema**: Windows (PowerShell)
- **Determinismo**: `deterministic` (`1/1`)

## Evidência observada

- `Test-Path secrets` retorna `False` (`NO_SECRETS_DIR`).
- `scripts/gerar_licenca.ps1:18-22` aborta com `Chave privada nao encontrada em: ...\secrets\private_license_key.pem`.
- `app/packaging/generate_license.py:28` executa `out_path.write_bytes(priv_pem)` sem `out_path.parent.mkdir(parents=True, exist_ok=True)`.
