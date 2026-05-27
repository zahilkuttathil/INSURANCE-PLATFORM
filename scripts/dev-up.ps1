[CmdletBinding()]
param(
    [switch]$Build,
    [string[]]$Services = @()
)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..")

if (-not (Test-Path '.env')) {
    Copy-Item '.env.example' '.env'
    Write-Host 'Created .env from .env.example. Review it for local overrides.'
}

$args = @('compose','-f','docker-compose.yml','-f','docker-compose.dev.yml','up','-d')
if ($Build) { $args += '--build' }
$args += $Services
& docker @args
