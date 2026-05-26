// =============================================================================
// monitoring.bicep
// Provisions Log Analytics workspace + Application Insights (workspace-based).
//
// Inputs:
//   prefix      - Resource name prefix
//   env         - Environment short name (dev|staging|prod)
//   location    - Azure region
//   tags        - Resource tags
//   retentionInDays - Log Analytics retention
// Outputs:
//   logAnalyticsId
//   appInsightsId
//   appInsightsConnectionString (secure)
//   appInsightsInstrumentationKey
// =============================================================================

@description('Resource name prefix (e.g. fsi).')
param prefix string

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Azure region.')
param location string

@description('Resource tags.')
param tags object = {}

@description('Log Analytics data retention in days.')
@minValue(30)
@maxValue(730)
param retentionInDays int = 30

var logAnalyticsName = '${prefix}-${env}-law'
var appInsightsName = '${prefix}-${env}-appi'

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: logAnalyticsName
  location: location
  tags: tags
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: retentionInDays
    features: {
      enableLogAccessUsingOnlyResourcePermissions: true
    }
  }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logAnalytics.id
    IngestionMode: 'LogAnalytics'
    publicNetworkAccessForIngestion: 'Enabled'
    publicNetworkAccessForQuery: 'Enabled'
  }
}

output logAnalyticsId string = logAnalytics.id
output logAnalyticsName string = logAnalytics.name
output logAnalyticsCustomerId string = logAnalytics.properties.customerId
output appInsightsId string = appInsights.id
output appInsightsName string = appInsights.name
output appInsightsInstrumentationKey string = appInsights.properties.InstrumentationKey
@secure()
output appInsightsConnectionString string = appInsights.properties.ConnectionString
@secure()
output logAnalyticsSharedKey string = logAnalytics.listKeys().primarySharedKey
