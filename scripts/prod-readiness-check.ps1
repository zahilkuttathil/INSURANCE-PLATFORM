[CmdletBinding()]
param(
  [Parameter(Mandatory)] [string] $ResourceGroup,
  [string] $Prefix = 'fsi',
  [string] $Environment = 'prod',
  [int] $BackupMaxAgeHours = 24
)

$ErrorActionPreference = 'Stop'
$results = New-Object System.Collections.Generic.List[object]
function Add-Check([string]$Name, [bool]$Pass, [string]$Evidence) {
  $results.Add([pscustomobject]@{ Check = $Name; Status = $(if ($Pass) { 'PASS' } else { 'FAIL' }); Evidence = $Evidence }) | Out-Null
}
function Try-Az([scriptblock]$Block) { try { & $Block } catch { $null } }

$kv = Try-Az { az keyvault list -g $ResourceGroup --query "[0]" -o json | ConvertFrom-Json }
Add-Check 'Key Vault exists' ($null -ne $kv) ($(if ($kv) { $kv.name } else { 'No Key Vault found' }))
if ($kv) {
  Add-Check 'Key Vault soft-delete enabled' ([bool]$kv.properties.enableSoftDelete) "enableSoftDelete=$($kv.properties.enableSoftDelete)"
  Add-Check 'Key Vault purge protection enabled' ([bool]$kv.properties.enablePurgeProtection) "enablePurgeProtection=$($kv.properties.enablePurgeProtection)"
}

$actionGroups = Try-Az { az monitor action-group list -g $ResourceGroup -o json | ConvertFrom-Json }
$wiredActionGroups = @($actionGroups | Where-Object { ($_.emailReceivers.Count + $_.webhookReceivers.Count + $_.smsReceivers.Count) -gt 0 })
Add-Check 'Alert action groups wired' ($wiredActionGroups.Count -gt 0) "$($wiredActionGroups.Count) action group(s) with receivers"

$alerts = Try-Az { az monitor scheduled-query list -g $ResourceGroup -o json | ConvertFrom-Json }
Add-Check 'Scheduled query alerts enabled' (@($alerts | Where-Object enabled).Count -ge 4) "$(@($alerts | Where-Object enabled).Count) enabled query alert(s)"

$pg = Try-Az { az postgres flexible-server list -g $ResourceGroup --query "[0]" -o json | ConvertFrom-Json }
Add-Check 'PostgreSQL exists' ($null -ne $pg) ($(if ($pg) { $pg.name } else { 'No PostgreSQL Flexible Server found' }))
if ($pg) {
  Add-Check 'PostgreSQL backup retention >= 35d in prod' ([int]$pg.backup.backupRetentionDays -ge 35) "retention=$($pg.backup.backupRetentionDays)"
  $backups = Try-Az { az postgres flexible-server backup list -g $ResourceGroup -n $pg.name -o json | ConvertFrom-Json }
  if ($backups) {
    $latest = @($backups | Sort-Object completedTime -Descending | Select-Object -First 1)[0]
    $age = (Get-Date).ToUniversalTime() - ([datetime]$latest.completedTime).ToUniversalTime()
    Add-Check 'PostgreSQL backup last success < 24h' ($age.TotalHours -lt $BackupMaxAgeHours) "latest=$($latest.completedTime); ageHours=$([math]::Round($age.TotalHours,2))"
  } else {
    Add-Check 'PostgreSQL backup last success < 24h' $false 'No backup metadata returned by Azure CLI'
  }
}

$cosmos = Try-Az { az cosmosdb list -g $ResourceGroup --query "[0]" -o json | ConvertFrom-Json }
Add-Check 'Cosmos DB exists' ($null -ne $cosmos) ($(if ($cosmos) { $cosmos.name } else { 'No Cosmos DB account found' }))
if ($cosmos) {
  Add-Check 'Cosmos continuous backup enabled' ($cosmos.backupPolicy.type -eq 'Continuous') "backupPolicy=$($cosmos.backupPolicy.type)"
}

$storage = Try-Az { az storage account list -g $ResourceGroup --query "[0]" -o json | ConvertFrom-Json }
Add-Check 'Storage account exists' ($null -ne $storage) ($(if ($storage) { $storage.name } else { 'No Storage account found' }))
if ($storage) {
  Add-Check 'Storage HTTPS only' ([bool]$storage.enableHttpsTrafficOnly) "httpsOnly=$($storage.enableHttpsTrafficOnly)"
  Add-Check 'Storage public blob access disabled' (-not [bool]$storage.allowBlobPublicAccess) "allowBlobPublicAccess=$($storage.allowBlobPublicAccess)"
}

$apps = Try-Az { az containerapp list -g $ResourceGroup -o json | ConvertFrom-Json }
Add-Check 'Container Apps managed identities configured' (@($apps | Where-Object { $_.identity.type -match 'UserAssigned' }).Count -eq @($apps).Count -and @($apps).Count -gt 0) "$(@($apps | Where-Object { $_.identity.type -match 'UserAssigned' }).Count)/$(@($apps).Count) apps use UAMI"
Add-Check 'Production revision mode supports rollback' (@($apps | Where-Object { $_.properties.configuration.activeRevisionsMode -eq 'Multiple' }).Count -ge 3) "$(@($apps | Where-Object { $_.properties.configuration.activeRevisionsMode -eq 'Multiple' }).Count) apps in Multiple mode"

$failed = @($results | Where-Object Status -eq 'FAIL')
$results | Format-Table -AutoSize
if ($failed.Count -gt 0) {
  Write-Error "$($failed.Count) production readiness check(s) failed."
}
