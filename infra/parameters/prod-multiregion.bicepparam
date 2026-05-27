using '../modules/multi_region.bicep'

param prefix = 'fsi'
param env = 'prod'
param primaryLocation = 'eastus2'
param secondaryLocation = 'westeurope'
param mode = 'ActivePassive'
param primaryOriginHostName = 'replace-with-primary-prod-fqdn.azurecontainerapps.io'
param secondaryOriginHostName = 'replace-with-secondary-prod-fqdn.azurecontainerapps.io'
param tags = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  environment: 'prod'
  resilience: 'multi-region'
}
