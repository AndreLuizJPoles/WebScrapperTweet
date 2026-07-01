param(
    [switch]$DryRun,
    [string]$Topic
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:WEBSCRAPPER_ROOT = $PSScriptRoot
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PSScriptRoot ".playwright-browsers"

$args_list = @()
if ($DryRun) { $args_list += "--dry-run" }
if ($Topic) { $args_list += "--topic"; $args_list += $Topic }

& .\.venv\Scripts\python.exe main.py @args_list
