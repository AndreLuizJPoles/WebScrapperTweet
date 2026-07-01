# Configura o ambiente Python isolado do projeto (rode uma vez)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Criando ambiente virtual em .venv ..." -ForegroundColor Cyan
py -3 -m venv .venv

Write-Host "Instalando dependencias ..." -ForegroundColor Cyan
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PSScriptRoot ".playwright-browsers"
.\.venv\Scripts\playwright.exe install chromium

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Arquivo .env criado a partir de .env.example — edite e coloque sua GROQ_API_KEY." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Pronto! Proximos passos:" -ForegroundColor Green
Write-Host "  1. Crie chave gratis em https://console.groq.com e coloque em .env (GROQ_API_KEY)"
Write-Host "  2. .\login.ps1          (login manual no X, primeira vez)"
Write-Host "  3. .\run.ps1 -DryRun    (teste sem publicar)"
Write-Host "  4. .\run.ps1            (executa de verdade)"
