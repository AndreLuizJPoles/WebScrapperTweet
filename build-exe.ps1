# Gera dist/pesquisar/pesquisar.exe (rode uma vez apos setup.ps1)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Instalando PyInstaller..." -ForegroundColor Cyan
.\.venv\Scripts\pip.exe install pyinstaller

Write-Host "Gerando executavel..." -ForegroundColor Cyan
.\.venv\Scripts\pyinstaller.exe pesquisar.spec --noconfirm

# Remove sessao fantasma criada dentro de dist/ (usa session/ do projeto)
$ghostSession = Join-Path $PSScriptRoot "dist\pesquisar\session"
if (Test-Path $ghostSession) {
    Remove-Item $ghostSession -Recurse -Force
    Write-Host "Removida session fantasma em dist/pesquisar/" -ForegroundColor Yellow
}

$launcher = @"
# Launcher do pesquisar.exe — usa session/ e .env do projeto
param(
    [Parameter(ValueFromRemainingArguments = `$true)]
    [string[]]`$Args
)

`$ProjectRoot = (Resolve-Path (Join-Path `$PSScriptRoot "..\..")).Path
`$env:WEBSCRAPPER_ROOT = `$ProjectRoot
`$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path `$ProjectRoot ".playwright-browsers"
& (Join-Path `$PSScriptRoot "pesquisar.exe") @Args
"@
Set-Content -Path (Join-Path $PSScriptRoot "dist\pesquisar\pesquisar-launcher.ps1") -Value $launcher -Encoding UTF8

Write-Host ""
Write-Host "Pronto! Use o launcher (recomendado):" -ForegroundColor Green
Write-Host "  .\dist\pesquisar\pesquisar-launcher.ps1 `"Copa do Mundo`""
Write-Host ""
Write-Host "Ou o .exe direto (tambem funciona apos este build):"
Write-Host "  .\dist\pesquisar\pesquisar.exe `"Copa do Mundo`""
Write-Host ""
Write-Host "session/ e .env ficam na raiz do projeto."
