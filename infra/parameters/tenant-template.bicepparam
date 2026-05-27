using '../modules/tenants.bicep'

param tenantId = 'contoso-life'
param prefix = 'fsi'
param env = 'prod'
param location = 'eastus'
param containerAppsEnvironmentId = '/subscriptions/<subscription-id>/resourceGroups/fsi-prod-rg/providers/Microsoft.App/managedEnvironments/fsi-prod-cae'
param acrLoginServer = '<acr-name>.azurecr.io'
param userAssignedIdentityId = '/subscriptions/<subscription-id>/resourceGroups/fsi-prod-rg/providers/Microsoft.ManagedIdentity/userAssignedIdentities/fsi-prod-api-uami'
param keyVaultUri = 'https://fsi-prod-kv.vault.azure.net/'
param storageAccountName = '<storage-account-name>'
param cosmosAccountName = '<cosmos-account-name>'
param cosmosDatabaseName = 'fsi'
param images = {
  api: '<acr-name>.azurecr.io/api:latest'
  claimsFunction: '<acr-name>.azurecr.io/claims-function:latest'
}
param tags = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  managedBy: 'bicep'
  environment: 'prod'
  tenantOnboarding: 'template'
}
