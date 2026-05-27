// =============================================================================
// cosmos.bicep
// Provisions an Azure Cosmos DB (NoSQL) account with database, containers,
// data-plane RBAC, diagnostics, and optional continuous backup.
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

@description('Cosmos SQL database name.')
param databaseName string = 'fsi'

@description('Containers to create. Each item: { name, partitionKey }.')
param containers array = [
  { name: 'claims', partitionKey: '/policyId' }
  { name: 'policies', partitionKey: '/policyId' }
  { name: 'events', partitionKey: '/aggregateId' }
]

@description('Enable Cosmos free tier (one per subscription).')
param enableFreeTier bool = false

@description('Principal IDs granted Cosmos DB Built-in Data Contributor.')
param dataContributorPrincipalIds array = []

@description('Log Analytics workspace id for diagnostic settings. Empty disables diagnostics.')
param logAnalyticsWorkspaceId string = ''

@description('Enable continuous backup for production-grade point-in-time restore.')
param enableContinuousBackup bool = false

@description('Additional Cosmos DB account locations for read replicas/failover. Each item: { locationName, failoverPriority, isZoneRedundant }.')
param geoReplicaLocations array = []

@description('TTL in seconds for cold operational documents. Default is 180 days; set -1 to disable expiration.')
param coldDataTtlSeconds int = 15552000

@description('Analytical storage TTL in seconds for archived cold data. -1 keeps analytical copies indefinitely.')
param analyticalStorageTtlSeconds int = -1

var cosmosAccountName = toLower('${prefix}-${env}-cosmos-${uniqueString(resourceGroup().id)}')

resource cosmosAccount 'Microsoft.DocumentDB/databaseAccounts@2024-05-15' = {
  name: cosmosAccountName
  location: location
  tags: tags
  kind: 'GlobalDocumentDB'
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    databaseAccountOfferType: 'Standard'
    enableFreeTier: enableFreeTier
    consistencyPolicy: {
      defaultConsistencyLevel: 'Session'
    }
    locations: concat([
      {
        locationName: location
        failoverPriority: 0
        isZoneRedundant: env == 'prod'
      }
    ], geoReplicaLocations)
    capabilities: [
      {
        name: 'EnableServerless'
      }
    ]
    backupPolicy: enableContinuousBackup ? {
      type: 'Continuous'
      continuousModeProperties: {
        tier: env == 'prod' ? 'Continuous30Days' : 'Continuous7Days'
      }
    } : {
      type: 'Periodic'
      periodicModeProperties: {
        backupIntervalInMinutes: 240
        backupRetentionIntervalInHours: 8
      }
    }
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: false
    minimalTlsVersion: 'Tls12'
    analyticalStorageConfiguration: { schemaType: 'WellDefined' }
  }
}

resource database 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases@2024-05-15' = {
  parent: cosmosAccount
  name: databaseName
  properties: {
    resource: {
      id: databaseName
    }
  }
}

resource cosmosContainers 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers@2024-05-15' = [for c in containers: {
  parent: database
  name: c.name
  properties: {
    resource: {
      id: c.name
      partitionKey: {
        paths: [ c.partitionKey ]
        kind: 'Hash'
      }
      defaultTtl: coldDataTtlSeconds
      analyticalStorageTtl: analyticalStorageTtlSeconds
      indexingPolicy: {
        indexingMode: 'consistent'
        automatic: true
        includedPaths: [ { path: '/*' } ]
        excludedPaths: [ { path: '/"_etag"/?' } ]
      }
    }
  }
}]

var cosmosDataContributorRoleDefinitionId = '${cosmosAccount.id}/sqlRoleDefinitions/00000000-0000-0000-0000-000000000002'
resource sqlRoleAssignments 'Microsoft.DocumentDB/databaseAccounts/sqlRoleAssignments@2024-05-15' = [for principalId in dataContributorPrincipalIds: {
  parent: cosmosAccount
  name: guid(cosmosAccount.id, principalId, 'cosmos-data-contributor')
  properties: {
    roleDefinitionId: cosmosDataContributorRoleDefinitionId
    principalId: principalId
    scope: cosmosAccount.id
  }
}]

resource diagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = if (!empty(logAnalyticsWorkspaceId)) {
  name: 'send-to-log-analytics'
  scope: cosmosAccount
  properties: {
    workspaceId: logAnalyticsWorkspaceId
    logs: [
      { category: 'DataPlaneRequests', enabled: true }
      { category: 'QueryRuntimeStatistics', enabled: true }
      { category: 'PartitionKeyStatistics', enabled: true }
      { category: 'ControlPlaneRequests', enabled: true }
    ]
    metrics: [
      { category: 'Requests', enabled: true }
    ]
  }
}

output cosmosAccountId string = cosmosAccount.id
output cosmosAccountName string = cosmosAccount.name
output cosmosEndpoint string = cosmosAccount.properties.documentEndpoint
output cosmosDatabaseName string = databaseName
