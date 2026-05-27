[CmdletBinding()]
param(
  [string] $ResourceGroup = 'fsi-prod-rg',
  [string] $WorkspaceName = 'fsi-prod-law',
  [string] $KeyVaultName = 'fsi-prod-kv',
  [string] $OutputPath = '.\compliance-quarterly.md',
  [switch] $Pdf
)
$ErrorActionPreference = 'Stop'
$generated = (Get-Date).ToUniversalTime().ToString('o')
$policy = az policy state summarize -o json | ConvertFrom-Json
$rotations = az keyvault secret list --vault-name $KeyVaultName --query "[?contains(name, 'jwt') || contains(name, 'postgres') || contains(name, 'cosmos')].[name,attributes.updated]" -o json | ConvertFrom-Json
$auditQuery = "AzureActivity | where TimeGenerated > ago(90d) | summarize count() by CategoryValue, ActivityStatusValue | order by count_ desc"
$audit = az monitor log-analytics query -w $WorkspaceName --analytics-query $auditQuery -o json | ConvertFrom-Json
$body = @"
# Quarterly Compliance Report

Generated: $generated
Resource group: $ResourceGroup
Workspace: $WorkspaceName
Key Vault: $KeyVaultName

## Policy compliance summary

````json
$($policy | ConvertTo-Json -Depth 20)
````

## Recent secret rotations

| Secret | Updated |
|---|---|
$($rotations | ForEach-Object { "| $($_[0]) | $($_[1]) |" } | Out-String)

## Audit log summary

````json
$($audit | ConvertTo-Json -Depth 20)
````

## Attestation

Controls are mapped in `infra/COMPLIANCE.md`. Exceptions require risk acceptance and due dates.
"@
$body | Set-Content $OutputPath -Encoding utf8
if ($Pdf) {
  $pandoc = Get-Command pandoc -ErrorAction SilentlyContinue
  if ($pandoc) { & $pandoc.Source $OutputPath -o ([IO.Path]::ChangeExtension($OutputPath, '.pdf')) } else { Write-Warning 'pandoc not installed; markdown report produced only.' }
}
Write-Host "Compliance report written to $OutputPath"
