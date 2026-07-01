# Gera dist/pesquisar/pesquisar.exe (rode uma vez apos setup.ps1)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Instalando PyInstaller..." -ForegroundColor Cyan
.\.venv\Scripts\pip.exe install pyinstaller

Write-Host "Gerando executavel..." -ForegroundColor Cyan
.\.venv\Scripts\pyinstaller.exe pesquisar.spec --noconfirm

Write-Host ""
Write-Host "Pronto! Executavel em:" -ForegroundColor Green
Write-Host "  dist\pesquisar\pesquisar.exe `"Copa do Mundo`""
Write-Host ""
Write-Host "Coloque session/ e .env na mesma pasta do .exe (ou rode de dentro do projeto)."
