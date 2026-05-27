param(
    [string]$ManifestDir = "agents\installed"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$manifests = Get-ChildItem -Path $ManifestDir -Filter "*.json"
foreach ($manifest in $manifests) {
    $json = Get-Content $manifest.FullName -Raw | ConvertFrom-Json
    Write-Host "Publishing $($json.id) to Copilot Studio, Foundry, and M365"
    $code = @"
import json
from pathlib import Path
from agents.publish import publish_to_copilot_studio, publish_to_foundry, publish_to_m365
manifest_path = Path(r'''$($manifest.FullName)''')
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
print(json.dumps([
    publish_to_copilot_studio(manifest),
    publish_to_foundry(manifest),
    publish_to_m365(manifest),
], indent=2))
"@
    $code | python -
}
