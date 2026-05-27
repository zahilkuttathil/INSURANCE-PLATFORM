[CmdletBinding(SupportsShouldProcess)]
param(
  [Parameter(Mandatory)] [string] $TenantId,
  [string] $ResourceGroup = 'fsi-prod-rg',
  [string] $TemplateFile = 'infra\modules\tenants.bicep',
  [string] $Location = 'eastus',
  [string] $SeedFile = '',
  [string] $RegistryEndpoint = ''
)
$ErrorActionPreference = 'Stop'
$tenantSlug = $TenantId.ToLowerInvariant().Replace('_','-')
Write-Host "Onboarding tenant $tenantSlug"
$rg = az group show -n $ResourceGroup -o json | ConvertFrom-Json
$cae = az containerapp env list -g $ResourceGroup --query "[0].id" -o tsv
$acr = az acr list -g $ResourceGroup --query "[0].loginServer" -o tsv
$identity = az identity list -g $ResourceGroup --query "[?contains(name, 'api')].id | [0]" -o tsv
$kvUri = az keyvault list -g $ResourceGroup --query "[0].properties.vaultUri" -o tsv
$storage = az storage account list -g $ResourceGroup --query "[0].name" -o tsv
$cosmos = az cosmosdb list -g $ResourceGroup --query "[0].name" -o tsv
if ($PSCmdlet.ShouldProcess($tenantSlug, 'Provision tenant isolation resources')) {
  az deployment group create -g $ResourceGroup -n "tenant-$tenantSlug-$(Get-Date -Format yyyyMMddHHmmss)" --template-file $TemplateFile --parameters tenantId=$tenantSlug location=$Location containerAppsEnvironmentId=$cae acrLoginServer=$acr userAssignedIdentityId=$identity keyVaultUri=$kvUri storageAccountName=$storage cosmosAccountName=$cosmos | Out-Host
}
if ($SeedFile -and (Test-Path $SeedFile)) {
  Write-Host "Seeding tenant data from $SeedFile"
  az storage blob upload --account-name $storage --container-name "$tenantSlug-documents" --file $SeedFile --name "seed/$(Split-Path $SeedFile -Leaf)" --auth-mode login --overwrite true | Out-Host
}
if ($RegistryEndpoint) {
  Invoke-RestMethod -Method Post -Uri $RegistryEndpoint -Body (@{ tenantId=$tenantSlug; status='active' } | ConvertTo-Json) -ContentType 'application/json'
}
Write-Host "Tenant $tenantSlug onboarded."
