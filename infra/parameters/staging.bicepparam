using '../main.bicep'

param prefix = 'fsi'
param env = 'staging'
param location = 'eastus'

param postgresAdminPassword = readEnvironmentVariable('POSTGRES_ADMIN_PASSWORD', '')

param postgresSku = {
  name: 'Standard_B2ms'
  tier: 'Burstable'
}

param keyVaultPurgeProtection = true
param enablePrivateEndpoints = false
param enableFrontDoor = false
param postgresBackupRetentionDays = 14
param enableCosmosContinuousBackup = false
param enableLoadTesting = true
param budgetContactEmails = [
  'ops-team@example.com'
]

param tags = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  managedBy: 'bicep'
  environment: 'staging'
  costCenter: 'engineering'
}
