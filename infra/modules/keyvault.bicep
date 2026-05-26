// =============================================================================
// keyvault.bicep
// Provisions Azure Key Vault with RBAC authorization.
//
// Inputs:
//   prefix, env, location, tags
//   tenantId         - AAD tenant id (defaults to subscription tenant)
//   skuName          - 'standard' or 'premium'
//   enablePurgeProtection - bool (recommended true for prod)
//   accessPrincipalIds - array of principal IDs to grant Secrets User role
// Outputs:
//   keyVaultId
//   keyVaultName
//   keyVaultUri
// =============================================================================

@description('Resource name prefix.')
param prefix string

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Azure region.')
param location string

@description('Resource tags.')
param tags object = {}

@description('AAD tenant id.')
param tenantId string = subscription().tenantId

@description('Key Vault SKU.')
@allowed([ 'standard', 'premium' ])
param skuName string = 'standard'

@description('Enable purge protection (recommended true for prod).')
param enablePurgeProtection bool = false

@description('Principal IDs granted the Key Vault Secrets User role.')
param accessPrincipalIds array = []

var keyVaultName = take(replace('${prefix}-${env}-kv', '--', '-'), 24)

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: keyVaultName
  location: location
  tags: tags
  properties: {
    tenantId: tenantId
    sku: {
      family: 'A'
      name: skuName
    }
    enableRbacAuthorization: true
    enableSoftDelete: true
    softDeleteRetentionInDays: 7
    enablePurgeProtection: enablePurgeProtection ? true : null
    publicNetworkAccess: 'Enabled'
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'AzureServices'
    }
  }
}

// Key Vault Secrets User: 4633458b-17de-41a5-8b08-937de103f396
var secretsUserRoleId = '4633458b-17de-41a5-8b08-937de103f396'

resource secretsUserAssignments 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for principalId in accessPrincipalIds: {
  name: guid(keyVault.id, principalId, secretsUserRoleId)
  scope: keyVault
  properties: {
    principalId: principalId
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', secretsUserRoleId)
    principalType: 'ServicePrincipal'
  }
}]

output keyVaultId string = keyVault.id
output keyVaultName string = keyVault.name
output keyVaultUri string = keyVault.properties.vaultUri
