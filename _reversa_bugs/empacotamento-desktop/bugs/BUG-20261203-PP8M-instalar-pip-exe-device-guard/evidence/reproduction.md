# Cápsula de Reprodução (BUG-20261203-PP8M)

- **Data**: 2026-12-03
- **Sistema**: Windows (PowerShell)
- **Determinismo**: `deterministic` (`1/1`)

## Comando executado

```powershell
& .\.venv\Scripts\python.exe --version
& .\.venv\Scripts\pip.exe --version
```

## Saída observada

```text
.\.venv\Scripts\python.exe --version -> Python 3.12.10 (exit 0)
.\.venv\Scripts\pip.exe --version -> ApplicationFailedException: Uma política de Controle de Aplicativo bloqueou este arquivo
```
