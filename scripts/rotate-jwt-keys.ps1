[CmdletBinding(SupportsShouldProcess)]
param(
  [Parameter(Mandatory)] [string] $KeyVaultName,
  [string] $Issuer = 'https://insurance-fsi.example.com',
  [int] $DualIssueDays = 14,
  [switch] $RetireOld
)
$ErrorActionPreference = 'Stop'
$kid = "jwt-$(Get-Date -Format yyyyMMddHHmmss)"
$rsa = [System.Security.Cryptography.RSA]::Create(2048)
try {
  $privatePem = [System.Text.Encoding]::ASCII.GetString($rsa.ExportRSAPrivateKeyPem())
  $publicPem = [System.Text.Encoding]::ASCII.GetString($rsa.ExportSubjectPublicKeyInfoPem())
  if ($PSCmdlet.ShouldProcess($KeyVaultName, "Publish new RS256 key $kid")) {
    az keyvault secret set --vault-name $KeyVaultName --name "jwt-private-$kid" --value $privatePem --tags kid=$kid issuer=$Issuer status=active notAfter=(Get-Date).AddDays($DualIssueDays).ToUniversalTime().ToString('o') | Out-Null
    az keyvault secret set --vault-name $KeyVaultName --name "jwt-public-$kid" --value $publicPem --tags kid=$kid issuer=$Issuer status=active jwks=published | Out-Null
    az keyvault secret set --vault-name $KeyVaultName --name 'jwt-current-kid' --value $kid | Out-Null
  }
  $jwks = @{ keys = @(@{ kid=$kid; kty='RSA'; use='sig'; alg='RS256'; x5c=@(); pem=$publicPem }) } | ConvertTo-Json -Depth 10
  $jwksPath = ".\jwks-$kid.json"
  $jwks | Set-Content $jwksPath -Encoding utf8
  Write-Host "New key $kid published. Dual-issue with previous key for $DualIssueDays days. JWKS: $jwksPath"
  if ($RetireOld) {
    $old = az keyvault secret list --vault-name $KeyVaultName --query "[?starts_with(name, 'jwt-private-') && tags.status=='active' && name!='jwt-private-$kid'].name" -o tsv
    foreach ($secretName in $old) {
      if ($PSCmdlet.ShouldProcess($secretName, 'Mark old JWT key retired')) {
        az keyvault secret set-attributes --vault-name $KeyVaultName --name $secretName --tags status=retired retiredAt=(Get-Date).ToUniversalTime().ToString('o') | Out-Null
      }
    }
  }
}
finally { $rsa.Dispose() }
