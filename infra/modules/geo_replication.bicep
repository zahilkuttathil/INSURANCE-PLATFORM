// =============================================================================
// geo_replication.bicep
// Prod-only disaster recovery resources in the paired region.
// =============================================================================

@description('Resource name prefix.')
param prefix string

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Primary Azure region.')
param location string

@description('Paired Azure region for DR replicas.')
param pairedLocation string

@description('Resource tags.')
param tags object = {}

@description('Source PostgreSQL Flexible Server resource id.')
param sourcePostgresServerId string

@description('PostgreSQL SKU name for replica.')
param skuName string

@description('PostgreSQL SKU tier for replica.')
@allowed([ 'Burstable', 'GeneralPurpose', 'MemoryOptimized' ])
param skuTier string

@description('Cosmos account id that is configured with the paired read region by cosmos.bicep.')
param cosmosAccountId string

var replicaName = toLower('${prefix}-${env}-pg-ro-${uniqueString(resourceGroup().id, pairedLocation)}')

resource postgresReadReplica 'Microsoft.DBforPostgreSQL/flexibleServers@2024-08-01' = {
  name: replicaName
  location: pairedLocation
  tags: union(tags, { role: 'dr-read-replica' })
  sku: {
    name: skuName
    tier: skuTier
  }
  properties: {
    createMode: 'Replica'
    sourceServerResourceId: sourcePostgresServerId
  }
}

output postgresReplicaId string = postgresReadReplica.id
output postgresReplicaName string = postgresReadReplica.name
output postgresReplicaFqdn string = postgresReadReplica.properties.fullyQualifiedDomainName
output cosmosAccountId string = cosmosAccountId
output primaryRegion string = location
output pairedRegion string = pairedLocation
