// =============================================================================
// backup.bicep
// Documents/centralizes native backup policy settings configured on data modules.
// PostgreSQL Flexible Server backup retention and Cosmos continuous backup are
// applied in their owning modules because those settings are resource properties.
// =============================================================================

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('PostgreSQL backup retention in days.')
@minValue(7)
@maxValue(35)
param postgresBackupRetentionDays int = 7

@description('Whether Cosmos DB continuous backup is enabled.')
param cosmosContinuousBackup bool = false

output postgresBackupPolicy object = {
  retentionDays: postgresBackupRetentionDays
  geoRedundantBackup: env == 'prod' ? 'Enabled' : 'Disabled'
}
output cosmosBackupPolicy object = {
  mode: cosmosContinuousBackup ? 'Continuous' : 'Periodic'
}
