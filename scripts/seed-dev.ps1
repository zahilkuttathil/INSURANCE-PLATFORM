[CmdletBinding()]
param(
    [int]$TimeoutSeconds = 120
)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..")

$deadline = (Get-Date).AddSeconds($TimeoutSeconds)
Write-Host 'Waiting for postgres health...'
do {
    $status = docker inspect --format '{{.State.Health.Status}}' fsi-postgres 2>$null
    if ($status -eq 'healthy') { break }
    Start-Sleep -Seconds 3
} while ((Get-Date) -lt $deadline)

if ($status -ne 'healthy') {
    throw "Postgres did not become healthy within $TimeoutSeconds seconds. Last status: $status"
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    python -m api.database.seed
} else {
    docker compose -f docker-compose.yml -f docker-compose.dev.yml exec api python -m api.database.seed
}
