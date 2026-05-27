<#
.SYNOPSIS
Exports the last 30 days of Azure Consumption usage to CSV.
#>
[CmdletBinding()]
param(
    [string]$OutputPath = "cost-report-last-30-days.csv",
    [string]$SubscriptionId = $env:AZURE_SUBSCRIPTION_ID
)

$ErrorActionPreference = 'Stop'

if (-not (Get-Command az -ErrorAction SilentlyContinue)) {
    throw 'Azure CLI (az) is required.'
}

if ($SubscriptionId) {
    az account set --subscription $SubscriptionId | Out-Null
}

$end = (Get-Date).ToUniversalTime().Date
$start = $end.AddDays(-30)
$startText = $start.ToString('yyyy-MM-dd')
$endText = $end.ToString('yyyy-MM-dd')

Write-Host "Exporting Azure consumption from $startText to $endText..."

$usage = az consumption usage list --start-date $startText --end-date $endText --output json | ConvertFrom-Json

$rows = $usage | ForEach-Object {
    [PSCustomObject]@{
        UsageDate          = $_.usageStart
        ResourceGroup      = $_.resourceGroup
        ResourceName       = $_.instanceName
        MeterCategory      = $_.meterDetails.meterCategory
        MeterSubCategory   = $_.meterDetails.meterSubCategory
        PretaxCost         = $_.pretaxCost
        Currency           = $_.currency
        ConsumedQuantity   = $_.consumedQuantity
        UnitOfMeasure      = $_.unitOfMeasure
        Tags               = ($_.tags | ConvertTo-Json -Compress)
    }
}

$rows | Export-Csv -Path $OutputPath -NoTypeInformation -Encoding UTF8
Write-Host "Wrote $($rows.Count) rows to $OutputPath"
