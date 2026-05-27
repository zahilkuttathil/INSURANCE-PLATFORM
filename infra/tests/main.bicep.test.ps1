$ErrorActionPreference = 'Stop'

$templateJson = az bicep build --file infra/main.bicep --stdout | ConvertFrom-Json
$requiredOutputs = @(
    'resourceGroupName',
    'acrLoginServer',
    'apiFqdn',
    'frontendFqdn',
    'serviceBusNamespaceName',
    'serviceBusSku',
    'budgetName',
    'geoReplicationPairedRegion'
)

foreach ($outputName in $requiredOutputs) {
    if (-not $templateJson.outputs.PSObject.Properties.Name.Contains($outputName)) {
        throw "Missing expected output '$outputName' from infra/main.bicep"
    }
}

Get-ChildItem infra/parameters -Filter *.bicepparam | ForEach-Object {
    az bicep build-params --file $_.FullName --stdout | Out-Null
}

Write-Host 'Bicep output and parameter validation passed.'
