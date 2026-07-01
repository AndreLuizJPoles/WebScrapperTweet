# Login manual no X.com (salva sessao em session/)
param(
    [switch]$Fresh
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:WEBSCRAPPER_ROOT = $PSScriptRoot
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PSScriptRoot ".playwright-browsers"

$args_list = @()
if ($Fresh) { $args_list += "--fresh" }

& .\.venv\Scripts\python.exe login.py @args_list
