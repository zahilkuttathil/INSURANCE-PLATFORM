using '../main.bicep'

param prefix = 'fsi'
param env = 'prod'
param location = 'eastus'

param postgresAdminPassword = readEnvironmentVariable('POSTGRES_ADMIN_PASSWORD', '')

param postgresSku = {
  name: 'Standard_D2ds_v5'
  tier: 'GeneralPurpose'
}

param keyVaultPurgeProtection = true
param enablePrivateEndpoints = true
param enableFrontDoor = true
param postgresBackupRetentionDays = 35
param enableCosmosContinuousBackup = true
param enableGeoReplication = true
param enableLoadTesting = true
param pairedRegion = 'westus'
param budgetContactEmails = [
  'ops-team@example.com'
]

param tags = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  managedBy: 'bicep'
  environment: 'prod'
  costCenter: 'engineering'
  compliance: 'sox-pci'
}
