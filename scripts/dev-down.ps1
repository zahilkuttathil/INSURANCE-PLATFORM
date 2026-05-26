[CmdletBinding()]
param(
    [switch]$Volumes
)

$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..")

$args = @('compose','-f','docker-compose.yml','-f','docker-compose.dev.yml','down')
if ($Volumes) { $args += '-v' }
& docker @args
