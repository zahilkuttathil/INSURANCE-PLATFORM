// =============================================================================
// private_endpoints.bicep
// Private endpoints + Private DNS zones for Postgres, Cosmos DB, and Storage.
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

@description('VNet id used for Private DNS zone links.')
param vnetId string

@description('Subnet id for Private Endpoints.')
param privateEndpointSubnetId string

@description('PostgreSQL Flexible Server resource id.')
param postgresServerId string

@description('Cosmos DB account resource id.')
param cosmosAccountId string

@description('Storage account resource id.')
param storageAccountId string

#disable-next-line no-hardcoded-env-urls
var dnsZones = [
  { name: 'privatelink.postgres.database.azure.com', service: 'postgres', targetId: postgresServerId, groupIds: [ 'postgresqlServer' ] }
  { name: 'privatelink.documents.azure.com', service: 'cosmos', targetId: cosmosAccountId, groupIds: [ 'Sql' ] }
  #disable-next-line no-hardcoded-env-urls
  { name: 'privatelink.blob.core.windows.net', service: 'storage-blob', targetId: storageAccountId, groupIds: [ 'blob' ] }
  #disable-next-line no-hardcoded-env-urls
  { name: 'privatelink.queue.core.windows.net', service: 'storage-queue', targetId: storageAccountId, groupIds: [ 'queue' ] }
]

resource zones 'Microsoft.Network/privateDnsZones@2024-06-01' = [for zone in dnsZones: {
  name: zone.name
  location: 'global'
  tags: tags
}]

resource links 'Microsoft.Network/privateDnsZones/virtualNetworkLinks@2024-06-01' = [for (zone, i) in dnsZones: {
  parent: zones[i]
  name: '${prefix}-${env}-${zone.service}-link'
  location: 'global'
  tags: tags
  properties: {
    registrationEnabled: false
    virtualNetwork: {
      id: vnetId
    }
  }
}]

resource endpoints 'Microsoft.Network/privateEndpoints@2024-05-01' = [for (zone, i) in dnsZones: {
  name: '${prefix}-${env}-${zone.service}-pe'
  location: location
  tags: tags
  properties: {
    subnet: {
      id: privateEndpointSubnetId
    }
    privateLinkServiceConnections: [
      {
        name: '${zone.service}-connection'
        properties: {
          privateLinkServiceId: zone.targetId
          groupIds: zone.groupIds
        }
      }
    ]
  }
}]

resource zoneGroups 'Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2024-05-01' = [for (zone, i) in dnsZones: {
  parent: endpoints[i]
  name: 'default'
  properties: {
    privateDnsZoneConfigs: [
      {
        name: '${zone.service}-dns'
        properties: {
          privateDnsZoneId: zones[i].id
        }
      }
    ]
  }
}]

output privateEndpointIds array = [for i in range(0, length(dnsZones)): endpoints[i].id]
