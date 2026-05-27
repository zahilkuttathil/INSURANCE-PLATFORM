[CmdletBinding()]
param(
  [string] $Scope = '',
  [double] $ThresholdPercent = 30,
  [string] $Repository = $env:GITHUB_REPOSITORY,
  [switch] $WhatIfOnly
)
$ErrorActionPreference = 'Stop'
if (-not $Scope) { $Scope = "/subscriptions/$((az account show --query id -o tsv))" }
$today = (Get-Date).Date
$thisStart = $today.AddDays(-7).ToString('yyyy-MM-dd')
$thisEnd = $today.ToString('yyyy-MM-dd')
$prevStart = $today.AddDays(-14).ToString('yyyy-MM-dd')
$prevEnd = $today.AddDays(-7).ToString('yyyy-MM-dd')
function Get-CostByService([string]$from,[string]$to) {
  $body = @{ type='ActualCost'; timeframe='Custom'; timePeriod=@{ from=$from; to=$to }; dataset=@{ granularity='None'; aggregation=@{ totalCost=@{ name='PreTaxCost'; function='Sum' } }; grouping=@(@{ type='Dimension'; name='ServiceName' }) } } | ConvertTo-Json -Depth 10
  $uri = "https://management.azure.com$Scope/providers/Microsoft.CostManagement/query?api-version=2023-03-01"
  $json = az rest --method post --uri $uri --body $body -o json | ConvertFrom-Json
  $map = @{}
  foreach ($row in $json.properties.rows) { $map[[string]$row[1]] = [double]$row[0] }
  return $map
}
$current = Get-CostByService $thisStart $thisEnd
$previous = Get-CostByService $prevStart $prevEnd
$findings = @()
foreach ($svc in $current.Keys) {
  $prev = if ($previous.ContainsKey($svc)) { [double]$previous[$svc] } else { 0.0 }
  $cur = [double]$current[$svc]
  if ($prev -gt 0) { $increase = (($cur - $prev) / $prev) * 100.0 } elseif ($cur -gt 0) { $increase = 100.0 } else { $increase = 0.0 }
  if ($increase -gt $ThresholdPercent) { $findings += [pscustomobject]@{ service=$svc; current=[math]::Round($cur,2); previous=[math]::Round($prev,2); increasePercent=[math]::Round($increase,2) } }
}
if ($findings.Count -eq 0) { Write-Host "No cost anomalies above $ThresholdPercent%."; exit 0 }
$findings | Format-Table | Out-String | Write-Host
if ($Repository -and -not $WhatIfOnly) {
  $body = "Cost anomaly detected for scope ``$Scope`` between $thisStart and $thisEnd.`n`n````json`n$($findings | ConvertTo-Json -Depth 5)`n````"
  gh issue create --repo $Repository --title "Cost anomaly: >$ThresholdPercent% week-over-week increase" --body $body --label "cost,ops" | Out-Host
}
