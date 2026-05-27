[CmdletBinding()]
param(
    [switch]$SkipInstall
)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..")

if (-not (Get-Command pre-commit -ErrorAction SilentlyContinue)) {
    if ($SkipInstall) {
        throw 'pre-commit is not installed and -SkipInstall was specified.'
    }
    Write-Host 'Installing pre-commit with pip...'
    python -m pip install --upgrade pre-commit
}

pre-commit install --install-hooks
pre-commit validate-config
Write-Host 'Pre-commit hooks installed successfully.'
