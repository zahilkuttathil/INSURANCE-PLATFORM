// =============================================================================
// main.bicep
// Top-level subscription-scoped template. Provisions resource group, then all
// platform resources for the Insurance Domain FSI Platform v2.0 Phase 1.
//
// Deploy:
//   az deployment sub create \
//     --location eastus \
//     --template-file infra/main.bicep \
//     --parameters infra/parameters/dev.bicepparam
// =============================================================================

targetScope = 'subscription'

@description('Resource name prefix (lowercase, 2-8 chars).')
@minLength(2)
@maxLength(8)
param prefix string = 'fsi'

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Azure region.')
param location string = 'eastus'

@description('Resource tags applied to all resources.')
param tags object = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  managedBy: 'bicep'
  environment: env
}

@description('PostgreSQL administrator login.')
param postgresAdminLogin string = 'fsiadmin'

@description('PostgreSQL administrator password.')
@secure()
param postgresAdminPassword string

@description('Container image refs per service. Use placeholder mcr.io/hello-world for first deploy.')
param images object = {
  api: 'mcr.microsoft.com/k8se/quickstart:latest'
  frontend: 'mcr.microsoft.com/k8se/quickstart:latest'
  claimsFunction: 'mcr.microsoft.com/k8se/quickstart:latest'
  voiceAgent: 'mcr.microsoft.com/k8se/quickstart:latest'
}

@description('PostgreSQL SKU per env.')
param postgresSku object = {
  name: 'Standard_B1ms'
  tier: 'Burstable'
}

@description('Whether to enable Key Vault purge protection (recommended true for prod).')
param keyVaultPurgeProtection bool = false

var rgName = '${prefix}-${env}-rg'

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: rgName
  location: location
  tags: tags
}

// User-assigned managed identity shared by all container apps for ACR pull + KV access.
module identity 'modules/identity.bicep' = {
  scope: rg
  name: 'identity'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
  }
}

module monitoring 'modules/monitoring.bicep' = {
  scope: rg
  name: 'monitoring'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
  }
}

module keyVault 'modules/keyvault.bicep' = {
  scope: rg
  name: 'keyvault'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    enablePurgeProtection: keyVaultPurgeProtection
    accessPrincipalIds: [ identity.outputs.principalId ]
  }
}

module acr 'modules/acr.bicep' = {
  scope: rg
  name: 'acr'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    pullPrincipalIds: [ identity.outputs.principalId ]
  }
}

module cosmos 'modules/cosmos.bicep' = {
  scope: rg
  name: 'cosmos'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
  }
}

module postgres 'modules/postgres.bicep' = {
  scope: rg
  name: 'postgres'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    administratorLogin: postgresAdminLogin
    administratorPassword: postgresAdminPassword
    skuName: postgresSku.name
    skuTier: postgresSku.tier
  }
}

module storage 'modules/storage.bicep' = {
  scope: rg
  name: 'storage'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    blobDataPrincipalIds: [ identity.outputs.principalId ]
    queueDataPrincipalIds: [ identity.outputs.principalId ]
  }
}

// Seed secrets into Key Vault. The Postgres password is supplied at deploy time;
// Cosmos/App Insights connection strings are looked up from the underlying resources.
module secrets 'modules/secrets.bicep' = {
  scope: rg
  name: 'secrets'
  params: {
    keyVaultName: keyVault.outputs.keyVaultName
    postgresAdminPassword: postgresAdminPassword
    postgresFqdn: postgres.outputs.postgresFqdn
    postgresDatabase: postgres.outputs.postgresDatabaseName
    postgresAdminLogin: postgres.outputs.postgresAdminLogin
    cosmosAccountName: cosmos.outputs.cosmosAccountName
    storageAccountName: storage.outputs.storageAccountName
    appInsightsConnectionString: monitoring.outputs.appInsightsConnectionString
  }
}

// Shared Container Apps Environment is created with the first app (api).
module apiApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-api'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: true
    logAnalyticsCustomerId: monitoring.outputs.logAnalyticsCustomerId
    logAnalyticsSharedKey: monitoring.outputs.logAnalyticsSharedKey
    serviceName: 'api'
    image: images.api
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 8000
    external: true
    minReplicas: 1
    maxReplicas: 5
    cpu: '0.5'
    memory: '1.0Gi'
    userAssignedIdentityId: identity.outputs.identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'POSTGRES_HOST', value: postgres.outputs.postgresFqdn }
      { name: 'POSTGRES_DB', value: postgres.outputs.postgresDatabaseName }
      { name: 'COSMOS_ENDPOINT', value: cosmos.outputs.cosmosEndpoint }
      { name: 'COSMOS_DB', value: cosmos.outputs.cosmosDatabaseName }
      { name: 'STORAGE_BLOB_ENDPOINT', value: storage.outputs.blobEndpoint }
      { name: 'STORAGE_QUEUE_ENDPOINT', value: storage.outputs.queueEndpoint }
      { name: 'KEYVAULT_URI', value: keyVault.outputs.keyVaultUri }
      { name: 'AZURE_CLIENT_ID', value: identity.outputs.clientId }
    ]
    secretRefs: [
      { name: 'POSTGRES_PASSWORD', keyVaultUrl: '${keyVault.outputs.keyVaultUri}secrets/postgres-admin-password' }
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', keyVaultUrl: '${keyVault.outputs.keyVaultUri}secrets/appinsights-connection-string' }
    ]
  }
  dependsOn: [ secrets ]
}

module frontendApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-frontend'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: false
    serviceName: 'frontend'
    image: images.frontend
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 3000
    external: true
    minReplicas: 1
    maxReplicas: 5
    cpu: '0.5'
    memory: '1.0Gi'
    userAssignedIdentityId: identity.outputs.identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'NEXT_PUBLIC_API_URL', value: 'https://${apiApp.outputs.appFqdn}' }
    ]
    secretRefs: [
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', keyVaultUrl: '${keyVault.outputs.keyVaultUri}secrets/appinsights-connection-string' }
    ]
  }
}

module claimsFunctionApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-claims-function'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: false
    serviceName: 'claims-function'
    image: images.claimsFunction
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 80
    external: false
    minReplicas: 0
    maxReplicas: 3
    cpu: '0.5'
    memory: '1.0Gi'
    userAssignedIdentityId: identity.outputs.identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'STORAGE_QUEUE_ENDPOINT', value: storage.outputs.queueEndpoint }
      { name: 'COSMOS_ENDPOINT', value: cosmos.outputs.cosmosEndpoint }
      { name: 'AZURE_CLIENT_ID', value: identity.outputs.clientId }
    ]
    secretRefs: [
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', keyVaultUrl: '${keyVault.outputs.keyVaultUri}secrets/appinsights-connection-string' }
    ]
  }
}

module voiceAgentApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-voice-agent'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: false
    serviceName: 'voice-agent'
    image: images.voiceAgent
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 8001
    external: true
    minReplicas: 1
    maxReplicas: 3
    cpu: '0.5'
    memory: '1.0Gi'
    userAssignedIdentityId: identity.outputs.identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'API_URL', value: 'https://${apiApp.outputs.appFqdn}' }
      { name: 'AZURE_CLIENT_ID', value: identity.outputs.clientId }
    ]
    secretRefs: [
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', keyVaultUrl: '${keyVault.outputs.keyVaultUri}secrets/appinsights-connection-string' }
    ]
  }
}

output resourceGroupName string = rg.name
output acrLoginServer string = acr.outputs.acrLoginServer
output keyVaultUri string = keyVault.outputs.keyVaultUri
output appInsightsName string = monitoring.outputs.appInsightsName
output cosmosEndpoint string = cosmos.outputs.cosmosEndpoint
output postgresFqdn string = postgres.outputs.postgresFqdn
output storageAccountName string = storage.outputs.storageAccountName
output apiFqdn string = apiApp.outputs.appFqdn
output frontendFqdn string = frontendApp.outputs.appFqdn
output voiceAgentFqdn string = voiceAgentApp.outputs.appFqdn
output userAssignedIdentityClientId string = identity.outputs.clientId
