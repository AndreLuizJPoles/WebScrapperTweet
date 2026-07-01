param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Tema,

    [int]$Limite = 15,
    [ValidateSet("ambos", "top", "recentes", "populares")]
    [string]$Modo = "ambos",
    [switch]$Headless
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:WEBSCRAPPER_ROOT = $PSScriptRoot
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PSScriptRoot ".playwright-browsers"

$args_list = @($Tema, "--limite", $Limite, "--modo", $Modo)
if ($Headless) { $args_list += "--headless" }

& .\.venv\Scripts\python.exe pesquisar.py @args_list
