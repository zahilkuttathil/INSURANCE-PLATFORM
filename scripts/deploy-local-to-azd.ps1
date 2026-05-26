[CmdletBinding()]
param(
    [string]$EnvironmentName = $env:AZD_ENV_NAME,
    [string]$Location = $env:AZURE_LOCATION,
    [switch]$ProvisionOnly
)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..")

if (-not (Get-Command azd -ErrorAction SilentlyContinue)) { throw 'azd is required.' }
if (-not $EnvironmentName) { $EnvironmentName = 'dev' }
if (-not $Location) { $Location = 'eastus' }

azd env select $EnvironmentName 2>$null
if ($LASTEXITCODE -ne 0) { azd env new $EnvironmentName --location $Location }
azd env set AZURE_LOCATION $Location

if ($ProvisionOnly) {
    azd provision
} else {
    azd up
}
