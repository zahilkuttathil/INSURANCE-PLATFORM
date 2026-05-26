// =============================================================================
// secrets.bicep
// Seeds Key Vault with platform secrets/connection strings used by Container Apps.
// All sensitive values are accepted via @secure() params or looked up via
// listConnectionStrings/listKeys on the underlying resources.
//
// Inputs:
//   keyVaultName
//   postgresAdminPassword (@secure)
//   postgresFqdn, postgresDatabase, postgresAdminLogin
//   cosmosAccountName
//   storageAccountName
//   appInsightsConnectionString (@secure)
// =============================================================================

@description('Key Vault name (existing).')
param keyVaultName string

@description('Postgres admin password to store.')
@secure()
param postgresAdminPassword string

@description('Postgres FQDN.')
param postgresFqdn string

@description('Postgres database name.')
param postgresDatabase string

@description('Postgres admin login.')
param postgresAdminLogin string

@description('Cosmos account name (existing) for primary key lookup.')
param cosmosAccountName string

@description('Storage account name (existing) for connection string lookup.')
param storageAccountName string

@description('App Insights connection string.')
@secure()
param appInsightsConnectionString string

resource kv 'Microsoft.KeyVault/vaults@2023-07-01' existing = {
  name: keyVaultName
}

resource cosmos 'Microsoft.DocumentDB/databaseAccounts@2024-05-15' existing = {
  name: cosmosAccountName
}

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' existing = {
  name: storageAccountName
}

var postgresConnString = 'postgresql://${postgresAdminLogin}:${postgresAdminPassword}@${postgresFqdn}:5432/${postgresDatabase}?sslmode=require'

resource pgPassword 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: kv
  name: 'postgres-admin-password'
  properties: {
    value: postgresAdminPassword
    contentType: 'text/plain'
  }
}

resource pgConn 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: kv
  name: 'postgres-connection-string'
  properties: {
    value: postgresConnString
    contentType: 'text/plain'
  }
}

resource cosmosKey 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: kv
  name: 'cosmos-primary-key'
  properties: {
    value: cosmos.listKeys().primaryMasterKey
    contentType: 'text/plain'
  }
}

resource storageKey 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: kv
  name: 'storage-connection-string'
  properties: {
    value: 'DefaultEndpointsProtocol=https;AccountName=${storage.name};AccountKey=${storage.listKeys().keys[0].value};EndpointSuffix=${environment().suffixes.storage}'
    contentType: 'text/plain'
  }
}

resource aiConn 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: kv
  name: 'appinsights-connection-string'
  properties: {
    value: appInsightsConnectionString
    contentType: 'text/plain'
  }
}
