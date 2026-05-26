// =============================================================================
// identity.bicep
// Provisions a User-Assigned Managed Identity used by Container Apps for
// ACR pull, Key Vault access, Cosmos/Storage data plane.
//
// Inputs: prefix, env, location, tags
// Outputs: identityId, principalId, clientId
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

resource uami 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-${env}-uami'
  location: location
  tags: tags
}

output identityId string = uami.id
output identityName string = uami.name
output principalId string = uami.properties.principalId
output clientId string = uami.properties.clientId
