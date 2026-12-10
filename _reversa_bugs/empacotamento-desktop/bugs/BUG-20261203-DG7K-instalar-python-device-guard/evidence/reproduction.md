# Cápsula de Reprodução (BUG-20261203-DG7K)

- **Data**: 2026-12-03
- **Sistema**: Windows (PowerShell / cmd.exe)
- **Determinismo**: `deterministic` (`1/1`)

## Comando executado

```powershell
where.exe python
& "C:\Users\jerfs\AppData\Local\Programs\Python\Python312\python.exe" --version
& "C:\Users\jerfs\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe" --version
```

## Saída observada

```text
where.exe python:
C:\Users\jerfs\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe
C:\Users\jerfs\AppData\Local\Programs\Python\Python312\python.exe
C:\Users\jerfs\AppData\Local\Programs\Python\Python313\python.exe
C:\Users\jerfs\AppData\Local\Microsoft\WindowsApps\python.exe

Python312\python.exe --version -> Python 3.12.10
hermes-agent\venv\Scripts\python.exe --version -> UnauthorizedAccessException (Acesso negado)
```

## Conclusão

O `where python` retorna o executável do `hermes-agent\venv` em primeiro lugar. Como o caminho não contém `WindowsApps`, `scripts/instalar.bat` o seleciona sem testar sua execução e falha ao rodar `-m venv`.
