[CmdletBinding(SupportsShouldProcess)]
param(
  [Parameter(Mandatory)] [string] $TenantId,
  [string] $ResourceGroup = 'fsi-prod-rg',
  [string] $ExportPath = ".\tenant-export-$TenantId.json",
  [switch] $ConfirmPurge
)
$ErrorActionPreference = 'Stop'
$tenantSlug = $TenantId.ToLowerInvariant().Replace('_','-')
if (-not $ConfirmPurge) { throw 'Use -ConfirmPurge after legal hold review to export and purge tenant data.' }
$storage = az storage account list -g $ResourceGroup --query "[0].name" -o tsv
$cosmos = az cosmosdb list -g $ResourceGroup --query "[0].name" -o tsv
$db = 'fsi'
Write-Host "Exporting tenant $tenantSlug data to $ExportPath"
$claims = az cosmosdb sql query -g $ResourceGroup -a $cosmos -d $db -c "$tenantSlug-claims" --query-text "SELECT * FROM c WHERE c.tenantId = '$tenantSlug'" -o json | ConvertFrom-Json
$events = az cosmosdb sql query -g $ResourceGroup -a $cosmos -d $db -c "$tenantSlug-events" --query-text "SELECT * FROM c WHERE c.tenantId = '$tenantSlug'" -o json | ConvertFrom-Json
@{ tenantId=$tenantSlug; exportedAt=(Get-Date).ToUniversalTime().ToString('o'); claims=$claims; events=$events } | ConvertTo-Json -Depth 20 | Set-Content $ExportPath -Encoding utf8
az storage blob upload --account-name $storage --container-name "$tenantSlug-exports" --file $ExportPath --name "gdpr-export-$(Get-Date -Format yyyyMMddHHmmss).json" --auth-mode login --overwrite true | Out-Host
if ($PSCmdlet.ShouldProcess($tenantSlug, 'Purge tenant Container Apps and data containers')) {
  foreach ($app in (az containerapp list -g $ResourceGroup --query "[?tags.tenantId=='$tenantSlug'].name" -o tsv)) { az containerapp delete -g $ResourceGroup -n $app --yes | Out-Host }
  foreach ($container in @("$tenantSlug-claims","$tenantSlug-events")) { az cosmosdb sql container delete -g $ResourceGroup -a $cosmos -d $db -n $container --yes | Out-Host }
  foreach ($container in @("$tenantSlug-documents","$tenantSlug-purge-evidence")) { az storage container delete --account-name $storage --name $container --auth-mode login | Out-Host }
}
Write-Host "GDPR offboarding complete for $tenantSlug; export retained at $ExportPath and storage export container."
