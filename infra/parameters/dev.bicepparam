using '../main.bicep'

param prefix = 'fsi'
param env = 'dev'
param location = 'eastus'

// Inject from CI via environment variable or KV reference at deploy time:
//   az deployment sub create --parameters postgresAdminPassword=$env:PG_PASSWORD ...
param postgresAdminPassword = readEnvironmentVariable('POSTGRES_ADMIN_PASSWORD', '')

param postgresSku = {
  name: 'Standard_B1ms'
  tier: 'Burstable'
}

param keyVaultPurgeProtection = false
param enablePrivateEndpoints = false
param enableFrontDoor = false
param postgresBackupRetentionDays = 7
param enableCosmosContinuousBackup = false
param budgetContactEmails = [
  'ops-team@example.com'
]

param tags = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  managedBy: 'bicep'
  environment: 'dev'
  costCenter: 'engineering'
}
