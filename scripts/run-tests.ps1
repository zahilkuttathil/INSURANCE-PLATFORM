[CmdletBinding()]
param(
    [switch]$Coverage
)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..")

$pythonSuites = @('api','mcp','voice-agent','domain')
foreach ($suite in $pythonSuites) {
    Write-Host "Running pytest for $suite..."
    $pytestArgs = @($suite)
    if ($Coverage) { $pytestArgs += @("--cov=$suite", "--cov-report=term") }
    pytest @pytestArgs
}

Write-Host 'Running frontend tests...'
Push-Location frontend
try {
    npm test -- --coverage --watchAll=false
} finally {
    Pop-Location
}
