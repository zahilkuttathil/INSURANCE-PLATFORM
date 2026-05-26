// =============================================================================
// acr.bicep
// Provisions Azure Container Registry with admin disabled, managed identity pull.
//
// Inputs:
//   prefix, env, location, tags
//   skuName       - 'Basic' | 'Standard' | 'Premium'
//   pullPrincipalIds - array of principal IDs granted AcrPull
// Outputs:
//   acrId
//   acrName
//   acrLoginServer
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

@description('ACR SKU.')
@allowed([ 'Basic', 'Standard', 'Premium' ])
param skuName string = 'Standard'

@description('Principal IDs that should receive the AcrPull role.')
param pullPrincipalIds array = []

// ACR names must be globally unique, alphanumeric only, 5-50 chars.
var acrName = toLower(replace('${prefix}${env}acr${uniqueString(resourceGroup().id)}', '-', ''))

resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
  name: acrName
  location: location
  tags: tags
  sku: {
    name: skuName
  }
  properties: {
    adminUserEnabled: false
    publicNetworkAccess: 'Enabled'
    zoneRedundancy: 'Disabled'
  }
}

// AcrPull: 7f951dda-4ed3-4680-a7ca-43fe172d538d
var acrPullRoleId = '7f951dda-4ed3-4680-a7ca-43fe172d538d'

resource pullAssignments 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for principalId in pullPrincipalIds: {
  name: guid(acr.id, principalId, acrPullRoleId)
  scope: acr
  properties: {
    principalId: principalId
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', acrPullRoleId)
    principalType: 'ServicePrincipal'
  }
}]

output acrId string = acr.id
output acrName string = acr.name
output acrLoginServer string = acr.properties.loginServer
