// =============================================================================
// tenants.bicep
// Tenant-aware Container Apps, Key Vault references, Storage containers, and
// Cosmos containers for isolated tenant onboarding.
// =============================================================================

@description('Tenant identifier. Use lowercase alphanumeric/hyphen values.')
param tenantId string

@description('Resource name prefix.')
param prefix string

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Azure region.')
param location string

@description('Resource tags.')
param tags object = {}

@description('Existing Container Apps environment resource id.')
param containerAppsEnvironmentId string

@description('ACR login server for tenant-aware images.')
param acrLoginServer string

@description('User-assigned identity resource id used by tenant Container Apps.')
param userAssignedIdentityId string

@description('Key Vault URI ending with a slash.')
param keyVaultUri string

@description('Existing Storage account name.')
param storageAccountName string

@description('Existing Cosmos DB account name.')
param cosmosAccountName string

@description('Existing Cosmos DB SQL database name.')
param cosmosDatabaseName string = 'fsi'

@description('Service image refs per tenant service.')
param images object = {
  api: 'mcr.microsoft.com/k8se/quickstart:latest'
  claimsFunction: 'mcr.microsoft.com/k8se/quickstart:latest'
}

@description('Tenant app services to deploy. Each item: { name, imageKey, targetPort, external }.')
param services array = [
  {
    name: 'api'
    imageKey: 'api'
    targetPort: 8000
    external: false
  }
  {
    name: 'claims-function'
    imageKey: 'claimsFunction'
    targetPort: 80
    external: false
  }
]

var tenantSlug = toLower(replace(tenantId, '_', '-'))
var tenantTags = union(tags, {
  tenantId: tenantSlug
  isolation: 'tenant'
})
var tenantStorageContainers = [
  '${tenantSlug}-documents'
  '${tenantSlug}-exports'
  '${tenantSlug}-purge-evidence'
]
var tenantCosmosContainers = [
  {
    name: '${tenantSlug}-claims'
    partitionKey: '/tenantId'
  }
  {
    name: '${tenantSlug}-events'
    partitionKey: '/tenantId'
  }
]

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' existing = {
  name: storageAccountName
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' existing = {
  parent: storage
  name: 'default'
}

resource tenantBlobContainers 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = [for containerName in tenantStorageContainers: {
  parent: blobService
  name: containerName
  properties: {
    publicAccess: 'None'
    metadata: {
      tenantId: tenantSlug
      gdprExportAllowed: 'true'
    }
  }
}]

resource cosmosAccount 'Microsoft.DocumentDB/databaseAccounts@2024-05-15' existing = {
  name: cosmosAccountName
}

resource cosmosDatabase 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases@2024-05-15' existing = {
  parent: cosmosAccount
  name: cosmosDatabaseName
}

resource tenantCosmos 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers@2024-05-15' = [for containerInfo in tenantCosmosContainers: {
  parent: cosmosDatabase
  name: containerInfo.name
  properties: {
    resource: {
      id: containerInfo.name
      partitionKey: {
        paths: [ containerInfo.partitionKey ]
        kind: 'Hash'
      }
      uniqueKeyPolicy: {
        uniqueKeys: [
          {
            paths: [ '/tenantId', '/claimId' ]
          }
        ]
      }
      indexingPolicy: {
        indexingMode: 'consistent'
        automatic: true
        includedPaths: [ { path: '/*' } ]
        excludedPaths: [ { path: '/"_etag"/?' } ]
      }
    }
  }
}]

resource tenantApps 'Microsoft.App/containerApps@2024-03-01' = [for service in services: {
  name: '${prefix}-${env}-${tenantSlug}-${service.name}'
  location: location
  tags: union(tenantTags, { service: service.name })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${userAssignedIdentityId}': {}
    }
  }
  properties: {
    environmentId: containerAppsEnvironmentId
    configuration: {
      activeRevisionsMode: env == 'prod' ? 'Multiple' : 'Single'
      ingress: {
        external: service.external
        targetPort: service.targetPort
        transport: 'auto'
        allowInsecure: false
        traffic: [
          {
            latestRevision: true
            weight: 100
          }
        ]
      }
      registries: [
        {
          server: acrLoginServer
          identity: userAssignedIdentityId
        }
      ]
      secrets: [
        {
          name: 'tenant-postgres-password'
          keyVaultUrl: '${keyVaultUri}secrets/${tenantSlug}-postgres-password'
          identity: userAssignedIdentityId
        }
        {
          name: 'tenant-cosmos-key'
          keyVaultUrl: '${keyVaultUri}secrets/${tenantSlug}-cosmos-key'
          identity: userAssignedIdentityId
        }
      ]
    }
    template: {
      containers: [
        {
          name: service.name
          image: images[service.imageKey]
          resources: {
            cpu: json('0.5')
            memory: '1.0Gi'
          }
          env: [
            { name: 'ENVIRONMENT', value: env }
            { name: 'TENANT_ID', value: tenantSlug }
            { name: 'TENANT_STORAGE_CONTAINER', value: '${tenantSlug}-documents' }
            { name: 'TENANT_EXPORT_CONTAINER', value: '${tenantSlug}-exports' }
            { name: 'TENANT_COSMOS_CLAIMS_CONTAINER', value: '${tenantSlug}-claims' }
            { name: 'COSMOS_PARTITION_KEY', value: '/tenantId' }
            { name: 'KEYVAULT_URI', value: keyVaultUri }
            { name: 'POSTGRES_PASSWORD', secretRef: 'tenant-postgres-password' }
            { name: 'COSMOS_KEY', secretRef: 'tenant-cosmos-key' }
          ]
        }
      ]
      scale: {
        minReplicas: env == 'prod' ? 1 : 0
        maxReplicas: env == 'prod' ? 10 : 3
      }
    }
  }
}]

output tenantId string = tenantSlug
output storageContainers array = tenantStorageContainers
output cosmosContainers array = [for containerInfo in tenantCosmosContainers: containerInfo.name]
output containerAppNames array = [for service in services: '${prefix}-${env}-${tenantSlug}-${service.name}']
