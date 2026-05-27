// =============================================================================
// identity.bicep
// Provisions per-service User-Assigned Managed Identities for Container Apps.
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

resource apiIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-${env}-api-uami'
  location: location
  tags: union(tags, { service: 'api' })
}

resource frontendIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-${env}-frontend-uami'
  location: location
  tags: union(tags, { service: 'frontend' })
}

resource claimsFunctionIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-${env}-claims-function-uami'
  location: location
  tags: union(tags, { service: 'claims-function' })
}

resource voiceAgentIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-${env}-voice-agent-uami'
  location: location
  tags: union(tags, { service: 'voice-agent' })
}

output identities object = {
  api: {
    identityId: apiIdentity.id
    identityName: apiIdentity.name
    principalId: apiIdentity.properties.principalId
    clientId: apiIdentity.properties.clientId
  }
  frontend: {
    identityId: frontendIdentity.id
    identityName: frontendIdentity.name
    principalId: frontendIdentity.properties.principalId
    clientId: frontendIdentity.properties.clientId
  }
  'claims-function': {
    identityId: claimsFunctionIdentity.id
    identityName: claimsFunctionIdentity.name
    principalId: claimsFunctionIdentity.properties.principalId
    clientId: claimsFunctionIdentity.properties.clientId
  }
  'voice-agent': {
    identityId: voiceAgentIdentity.id
    identityName: voiceAgentIdentity.name
    principalId: voiceAgentIdentity.properties.principalId
    clientId: voiceAgentIdentity.properties.clientId
  }
}

// Backwards-compatible outputs map to the API identity.
output identityId string = apiIdentity.id
output identityName string = apiIdentity.name
output principalId string = apiIdentity.properties.principalId
output clientId string = apiIdentity.properties.clientId
