[CmdletBinding()]
param(
  [Parameter(Mandatory)] [string] $AppInsightsAppId,
  [Parameter(Mandatory)] [string] $ApiKey,
  [int] $AvailabilityTarget = 99.9,
  [int] $Month = (Get-Date).Month,
  [int] $Year = (Get-Date).Year
)
$ErrorActionPreference = 'Stop'
$start = Get-Date -Year $Year -Month $Month -Day 1 -Hour 0 -Minute 0 -Second 0
$end = $start.AddMonths(1)
$query = @"
requests
| where timestamp between (datetime($($start.ToUniversalTime().ToString('o'))) .. datetime($($end.ToUniversalTime().ToString('o'))))
| where cloud_RoleName =~ 'api'
| summarize total=count(), failed=countif(success == false)
| extend availability=iff(total == 0, 100.0, todouble(total-failed)/todouble(total)*100.0)
"@
$encoded = [System.Uri]::EscapeDataString($query)
$uri = "https://api.applicationinsights.io/v1/apps/$AppInsightsAppId/query?query=$encoded"
$response = Invoke-RestMethod -Headers @{ 'x-api-key' = $ApiKey } -Uri $uri
$row = $response.tables[0].rows[0]
$total = [double]$row[0]; $failed = [double]$row[1]; $availability = [double]$row[2]
$minutesInMonth = ($end - $start).TotalMinutes
$budgetMinutes = $minutesInMonth * ((100 - $AvailabilityTarget) / 100)
$burnedMinutes = $minutesInMonth * ((100 - $availability) / 100)
[pscustomobject]@{
  Month = "$Year-$('{0:d2}' -f $Month)"
  TotalRequests = $total
  FailedRequests = $failed
  Availability = [math]::Round($availability, 4)
  ErrorBudgetMinutes = [math]::Round($budgetMinutes, 2)
  BurnedMinutes = [math]::Round($burnedMinutes, 2)
  RemainingMinutes = [math]::Round([math]::Max(0, $budgetMinutes - $burnedMinutes), 2)
  BurnPercent = [math]::Round(($burnedMinutes / [math]::Max($budgetMinutes, 0.01)) * 100, 2)
} | Format-List
