# Cápsula de Reprodução

- **Bug:** `BUG-20261130-NK90`
- **Comando:** `powershell -ExecutionPolicy Bypass -File .\app\packaging\build_desktop.ps1`
- **Ferramenta:** Nuitka 4.4 (Python 3.11)
- **Erro observado:**
  `FATAL: pywebview: Conflict between user and plugin decision for module 'webview.platforms.android'.`
  `Nuitka-Reports: Compilation crash report written to file 'nuitka-crash-report.xml'.`
- **Classificação:** `deterministic` (`1/1`)
