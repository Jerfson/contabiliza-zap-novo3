@echo off
setlocal EnableExtensions

REM Raiz do projeto (uma pasta acima de scripts\)
for %%I in ("%~dp0..") do set "ROOT=%%~fI"
cd /d "%ROOT%"

echo ============================================
echo   Instalador ContabilizaZap (Python Oficial)
echo ============================================
echo Pasta do projeto: %ROOT%
echo.

REM 1. Localiza Python oficial ou instala automaticamente
set "PYTHON_EXE="
for /f "delims=" %%P in ('where python 2^>nul') do (
    if not defined PYTHON_EXE (
        echo %%P | findstr /L /I "\venv\ \.venv\ WindowsApps" >nul
        if errorlevel 1 (
            "%%P" -c "import sys, venv" >nul 2>nul
            if not errorlevel 1 set "PYTHON_EXE=%%P"
        )
    )
)
if not defined PYTHON_EXE call :check_python "%LocalAppData%\Programs\Python\Python311\python.exe"
if not defined PYTHON_EXE call :check_python "%LocalAppData%\Programs\Python\Python312\python.exe"
if not defined PYTHON_EXE call :check_python "%LocalAppData%\Programs\Python\Python313\python.exe"

if not defined PYTHON_EXE (
    echo [0/4] Python nao encontrado. Baixando e instalando Python 3.11.9 oficial...
    set "PY_SETUP=%TEMP%\python-3.11.9-amd64.exe"
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe' -OutFile '%TEMP%\python-3.11.9-amd64.exe'"
    if errorlevel 1 (
        echo [ERRO] Falha ao baixar o instalador oficial do Python. Verifique a internet.
        pause
        exit /b 1
    )
    "%TEMP%\python-3.11.9-amd64.exe" /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar o Python 3.11.9.
        pause
        exit /b 1
    )
    del /f /q "%TEMP%\python-3.11.9-amd64.exe" >nul 2>nul
    set "PYTHON_EXE=%LocalAppData%\Programs\Python\Python311\python.exe"
)

if not exist "%PYTHON_EXE%" (
    echo [ERRO] Nao foi possivel localizar o python.exe apos a instalacao.
    pause
    exit /b 1
)
echo Python detectado: %PYTHON_EXE%

REM 2. Cria ambiente virtual (.venv) se nao existir
if not exist "%ROOT%\.venv\Scripts\pythonw.exe" (
    echo [1/4] Criando ambiente virtual ^(.venv^)...
    "%PYTHON_EXE%" -m venv "%ROOT%\.venv"
    if errorlevel 1 (
        echo [ERRO] Falha ao criar .venv.
        pause
        exit /b 1
    )
) else (
    echo [1/4] Ambiente virtual ^(.venv^) ja existe.
)

REM 3. Instala dependencias Python
echo [2/4] Instalando dependencias Python...
"%ROOT%\.venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>nul
"%ROOT%\.venv\Scripts\python.exe" -m pip install -r "%ROOT%\requirements.txt"
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias do requirements.txt.
    pause
    exit /b 1
)

REM 4. Prepara runtime (Node, PostgreSQL, Evolution API) se ainda nao existir
if not exist "%ROOT%\runtime\evolution-api\dist\main.js" (
    echo [3/4] Preparando runtime local ^(Node, PostgreSQL e Evolution API^)...
    powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%\app\packaging\prepare_runtime.ps1"
    if errorlevel 1 (
        echo [ERRO] Falha ao preparar o runtime local.
        pause
        exit /b 1
    )
) else (
    echo [3/4] Pasta runtime\ ja esta pronta.
)

REM 5. Cria atalho na Area de Trabalho
echo [4/4] Criando atalho na Area de Trabalho...
powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%\scripts\criar_atalho_cliente.ps1" -InstallDir "%ROOT%"
if errorlevel 1 (
    echo [ERRO] Falha ao criar o atalho na Area de Trabalho.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Instalacao concluida com sucesso!
echo   Use o icone "ContabilizaZap" na Area de Trabalho.
echo ============================================
pause
exit /b 0

:check_python
if exist "%~1" (
    "%~1" -c "import sys, venv" >nul 2>nul
    if not errorlevel 1 set "PYTHON_EXE=%~1"
)
exit /b 0
