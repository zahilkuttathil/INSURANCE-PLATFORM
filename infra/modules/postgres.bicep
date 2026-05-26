// =============================================================================
// postgres.bicep
// Provisions Azure Database for PostgreSQL Flexible Server with a single DB.
//
// Inputs:
//   prefix, env, location, tags
//   administratorLogin       - admin username
//   administratorPassword    - @secure() admin password (from Key Vault / param file)
//   skuName, skuTier         - compute SKU
//   storageSizeGB
//   postgresVersion
//   databaseName
// Outputs:
//   postgresServerId
//   postgresServerName
//   postgresFqdn
//   databaseName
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

@description('Postgres administrator login.')
param administratorLogin string = 'fsiadmin'

@description('Postgres administrator password.')
@secure()
param administratorPassword string

@description('SKU name (e.g. Standard_B1ms).')
param skuName string = 'Standard_B1ms'

@description('SKU tier.')
@allowed([ 'Burstable', 'GeneralPurpose', 'MemoryOptimized' ])
param skuTier string = 'Burstable'

@description('Storage size in GB.')
@minValue(32)
param storageSizeGB int = 32

@description('PostgreSQL major version.')
@allowed([ '14', '15', '16' ])
param postgresVersion string = '16'

@description('Application database name.')
param databaseName string = 'fsi'

var postgresServerName = toLower('${prefix}-${env}-pg-${uniqueString(resourceGroup().id)}')

resource postgres 'Microsoft.DBforPostgreSQL/flexibleServers@2024-08-01' = {
  name: postgresServerName
  location: location
  tags: tags
  sku: {
    name: skuName
    tier: skuTier
  }
  properties: {
    version: postgresVersion
    administratorLogin: administratorLogin
    administratorLoginPassword: administratorPassword
    storage: {
      storageSizeGB: storageSizeGB
      autoGrow: 'Enabled'
    }
    backup: {
      backupRetentionDays: 7
      geoRedundantBackup: 'Disabled'
    }
    highAvailability: {
      mode: 'Disabled'
    }
    authConfig: {
      activeDirectoryAuth: 'Enabled'
      passwordAuth: 'Enabled'
      tenantId: subscription().tenantId
    }
  }
}

resource allowAzureServices 'Microsoft.DBforPostgreSQL/flexibleServers/firewallRules@2024-08-01' = {
  parent: postgres
  name: 'AllowAllAzureServices'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

resource appDatabase 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2024-08-01' = {
  parent: postgres
  name: databaseName
  properties: {
    charset: 'UTF8'
    collation: 'en_US.utf8'
  }
}

output postgresServerId string = postgres.id
output postgresServerName string = postgres.name
output postgresFqdn string = postgres.properties.fullyQualifiedDomainName
output postgresDatabaseName string = databaseName
output postgresAdminLogin string = administratorLogin
