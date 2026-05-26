// =============================================================================
// cosmos.bicep
// Provisions an Azure Cosmos DB (NoSQL) account with a database and containers.
//
// Inputs:
//   prefix, env, location, tags
//   databaseName     - SQL database name
//   containers       - array of { name, partitionKey } objects
//   enableFreeTier   - bool (only one per subscription)
// Outputs:
//   cosmosAccountId
//   cosmosAccountName
//   cosmosEndpoint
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
    locations: [
      {
        locationName: location
        failoverPriority: 0
        isZoneRedundant: false
      }
    ]
    capabilities: [
      {
        name: 'EnableServerless'
      }
    ]
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: false
    minimalTlsVersion: 'Tls12'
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
      indexingPolicy: {
        indexingMode: 'consistent'
        automatic: true
        includedPaths: [ { path: '/*' } ]
        excludedPaths: [ { path: '/"_etag"/?' } ]
      }
    }
  }
}]

output cosmosAccountId string = cosmosAccount.id
output cosmosAccountName string = cosmosAccount.name
output cosmosEndpoint string = cosmosAccount.properties.documentEndpoint
output cosmosDatabaseName string = databaseName
