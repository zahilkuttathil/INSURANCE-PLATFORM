[CmdletBinding()]
param(
  [string] $ResourceGroup = 'fsi-prod-rg',
  [string] $OutputDirectory = '.\audit-bundle',
  [int] $LogSampleHours = 24
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$stamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$bundle = Join-Path $OutputDirectory "fsi-audit-bundle-$stamp"
New-Item -ItemType Directory -Force -Path $bundle | Out-Null
az policy assignment list -o json | Set-Content (Join-Path $bundle 'policy-assignments.json') -Encoding utf8
az monitor activity-log list --offset 30d -o json | Set-Content (Join-Path $bundle 'change-history-30d.json') -Encoding utf8
az group show -n $ResourceGroup -o json | Set-Content (Join-Path $bundle 'resource-group.json') -Encoding utf8
az resource list -g $ResourceGroup -o json | Set-Content (Join-Path $bundle 'resource-inventory.json') -Encoding utf8
$workspace = az monitor log-analytics workspace list -g $ResourceGroup --query '[0].customerId' -o tsv
if ($workspace) {
  az monitor log-analytics query -w $workspace --analytics-query "AzureActivity | where TimeGenerated > ago(${LogSampleHours}h) | take 200" -o json | Set-Content (Join-Path $bundle 'activity-log-samples.json') -Encoding utf8
}
@{
  generatedAt = (Get-Date).ToUniversalTime().ToString('o')
  resourceGroup = $ResourceGroup
  contents = @('policy-assignments','control-attestations','activity-log-samples','change-history','resource-inventory')
  note = 'Attach signed management attestations and auditor request IDs before sharing externally.'
} | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $bundle 'manifest.json') -Encoding utf8
Compress-Archive -Path (Join-Path $bundle '*') -DestinationPath "$bundle.zip" -Force
Write-Host "Audit bundle written to $bundle.zip"
