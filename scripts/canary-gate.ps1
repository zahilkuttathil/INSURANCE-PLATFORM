[CmdletBinding()]
param(
  [Parameter(Mandatory)] [string] $AppInsightsName,
  [Parameter(Mandatory)] [string] $ResourceGroup,
  [Parameter(Mandatory)] [string] $ServiceName,
  [int] $WindowMinutes = 10,
  [double] $MaxErrorRatePercent = 0.5,
  [int] $MaxP95Ms = 500,
  [string] $SubscriptionId = $env:AZURE_SUBSCRIPTION_ID
)
$ErrorActionPreference = 'Stop'
if (-not $SubscriptionId) { $SubscriptionId = (az account show --query id -o tsv) }
$app = az monitor app-insights component show -g $ResourceGroup -a $AppInsightsName -o json | ConvertFrom-Json
$appId = $app.appId
$query = @"
let windowStart = ago(${WindowMinutes}m);
requests
| where timestamp >= windowStart
| where cloud_RoleName has '$ServiceName' or name has '$ServiceName' or url has '$ServiceName'
| summarize total=count(), failed=countif(success == false), p95=percentile(duration, 95)
| extend errorRatePercent = iif(total == 0, 0.0, todouble(failed) * 100.0 / todouble(total))
"@
$result = az monitor app-insights query --app $appId --analytics-query $query -o json | ConvertFrom-Json
if (-not $result.tables -or -not $result.tables[0].rows -or $result.tables[0].rows.Count -eq 0) {
  Write-Warning "No request telemetry found for $ServiceName in the last $WindowMinutes minutes; passing gate to avoid blocking cold services."
  exit 0
}
$row = $result.tables[0].rows[0]
$total = [int]$row[0]
$failed = [int]$row[1]
$p95 = [double]$row[2]
$errorRate = [double]$row[3]
Write-Host ("Canary gate: service={0}; requests={1}; failed={2}; errorRate={3:N3}%; p95={4:N1}ms" -f $ServiceName,$total,$failed,$errorRate,$p95)
if ($errorRate -gt $MaxErrorRatePercent) { throw "Canary failed: error rate $errorRate% > $MaxErrorRatePercent%" }
if ($p95 -gt $MaxP95Ms) { throw "Canary failed: p95 $p95 ms > $MaxP95Ms ms" }
