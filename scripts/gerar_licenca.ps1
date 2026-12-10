param(
    [string]$Hwid = "",
    [string]$Cliente = "",
    [string]$Dias = ""
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Push-Location $Root

try {
    $Python = Join-Path $Root ".venv\Scripts\python.exe"
    if (-not (Test-Path $Python)) {
        $Python = "python"
    }

    $KeyPath = Join-Path $Root "secrets\private_license_key.pem"
    if (-not (Test-Path $KeyPath)) {
        Write-Host "Chave privada nao encontrada em: $KeyPath" -ForegroundColor Red
        $Gerar = (Read-Host "Deseja gerar um novo par de chaves agora? [S/N]").Trim()
        if ($Gerar -match '^[Ss]$') {
            & $Python -m app.packaging.generate_license keygen --out $KeyPath
            if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
            Write-Host ""
            Write-Host "IMPORTANTE: se esta for uma chave nova, atualize DEFAULT_PUBLIC_KEY_B64 em app/services/licensing.py antes de distribuir." -ForegroundColor Yellow
        } else {
            Write-Host "Copie seu private_license_key.pem para $KeyPath ou gere com: $Python -m app.packaging.generate_license keygen"
            exit 1
        }
    }

    if (-not $Hwid) {
        $Hwid = (Read-Host "Codigo da Maquina (HWID)").Trim()
    }
    if (-not $Hwid) {
        Write-Host "HWID obrigatorio." -ForegroundColor Red
        exit 1
    }

    if (-not $Cliente) {
        $Cliente = (Read-Host "Nome do cliente/escritorio (padrao: Cliente)").Trim()
        if (-not $Cliente) { $Cliente = "Cliente" }
    }

    if ($PSBoundParameters.ContainsKey("Dias") -eq $false) {
        $Dias = (Read-Host "Validade em dias (ex: 30, 90, ou Enter para vitalicia)").Trim()
    }

    $ArgsList = @(
        "-m", "app.packaging.generate_license", "issue",
        "--key", $KeyPath,
        "--hwid", $Hwid,
        "--licensee", $Cliente
    )

    if ($Dias -match '^\d+$') {
        $ArgsList += @("--days", $Dias)
    }

    $Output = & $Python @ArgsList
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }

    $Output | ForEach-Object { Write-Host $_ }

    $Token = ($Output | Where-Object { $_ -like "CZ1.*" } | Select-Object -First 1)
    if ($Token) {
        Set-Clipboard -Value $Token.Trim()
        Write-Host ""
        Write-Host "Chave copiada para a area de transferencia (Ctrl+V)." -ForegroundColor Green
    }
}
finally {
    Pop-Location
}
