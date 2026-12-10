$ErrorActionPreference = "SilentlyContinue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$running = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue
if (-not $running) {
    $env:HOST = "0.0.0.0"
    Start-Process -FilePath "python" -ArgumentList "app\main.py" -WorkingDirectory $root -WindowStyle Minimized
    Start-Sleep -Seconds 2
}

Start-Process "http://localhost:3000"
