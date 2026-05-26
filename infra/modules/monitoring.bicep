// =============================================================================
// monitoring.bicep
// Provisions Log Analytics, Application Insights, availability tests, alerts.
// Data-service diagnostic settings are configured by the data modules using the
// Log Analytics workspace id output from this module.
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

@description('Optional API FQDN for availability tests. Empty disables test.')
param apiFqdn string = ''

@description('Optional frontend FQDN for availability tests. Empty disables test.')
param frontendFqdn string = ''

var logAnalyticsName = '${prefix}-${env}-law'
var appInsightsName = '${prefix}-${env}-appi'
var availabilityTests = [
  { name: 'api-health', url: !empty(apiFqdn) ? 'https://${apiFqdn}/health' : '', enabled: !empty(apiFqdn) }
  { name: 'frontend-root', url: !empty(frontendFqdn) ? 'https://${frontendFqdn}/' : '', enabled: !empty(frontendFqdn) }
]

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

resource webTests 'Microsoft.Insights/webtests@2022-06-15' = [for test in availabilityTests: if (test.enabled) {
  name: '${prefix}-${env}-${test.name}'
  location: location
  tags: union(tags, {
    'hidden-link:${appInsights.id}': 'Resource'
  })
  kind: 'standard'
  properties: {
    SyntheticMonitorId: '${prefix}-${env}-${test.name}'
    Name: '${prefix}-${env}-${test.name}'
    Enabled: true
    Frequency: 300
    Timeout: 30
    Kind: 'standard'
    RetryEnabled: true
    Locations: [
      { Id: 'us-fl-mia-edge' }
      { Id: 'us-va-ash-azr' }
    ]
    Request: {
      RequestUrl: test.url
      HttpVerb: 'GET'
      ParseDependentRequests: false
    }
    ValidationRules: {
      ExpectedHttpStatusCode: 200
      SSLCheck: true
      SSLCertRemainingLifetimeCheck: 7
    }
  }
}]

resource highErrorRate 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = {
  name: '${prefix}-${env}-alert-high-error-rate'
  location: location
  tags: tags
  properties: {
    displayName: 'High API error rate > 5% over 5 minutes'
    description: 'Alerts when failed requests exceed 5% in a 5-minute window.'
    severity: 2
    enabled: true
    scopes: [ logAnalytics.id ]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT5M'
    criteria: {
      allOf: [
        {
          query: 'requests | summarize total=count(), failed=countif(success == false) | extend errorRate = todouble(failed) / todouble(total) * 100 | where total > 20 and errorRate > 5'
          timeAggregation: 'Count'
          operator: 'GreaterThan'
          threshold: 0
          failingPeriods: {
            numberOfEvaluationPeriods: 1
            minFailingPeriodsToAlert: 1
          }
        }
      ]
    }
  }
}

resource dbConnectionFailures 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = {
  name: '${prefix}-${env}-alert-db-connection-failures'
  location: location
  tags: tags
  properties: {
    displayName: 'Database connection failures'
    description: 'Detects PostgreSQL connection failures in logs.'
    severity: 2
    enabled: true
    scopes: [ logAnalytics.id ]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT5M'
    criteria: {
      allOf: [
        {
          query: 'AzureDiagnostics | where Category has "PostgreSQL" | where Message has_any ("connection failed", "remaining connection slots", "FATAL") | summarize count()'
          timeAggregation: 'Count'
          operator: 'GreaterThan'
          threshold: 0
          failingPeriods: {
            numberOfEvaluationPeriods: 1
            minFailingPeriodsToAlert: 1
          }
        }
      ]
    }
  }
}

resource keyVaultDenied 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = {
  name: '${prefix}-${env}-alert-kv-access-denied'
  location: location
  tags: tags
  properties: {
    displayName: 'Key Vault access denied'
    description: 'Detects Key Vault 403/denied access signals from service telemetry.'
    severity: 2
    enabled: true
    scopes: [ logAnalytics.id ]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT5M'
    criteria: {
      allOf: [
        {
          query: 'traces | where message has_any ("KeyVault", "Key Vault", "SecretClient") and message has_any ("403", "Forbidden", "access denied") | summarize count()'
          timeAggregation: 'Count'
          operator: 'GreaterThan'
          threshold: 0
          failingPeriods: {
            numberOfEvaluationPeriods: 1
            minFailingPeriodsToAlert: 1
          }
        }
      ]
    }
  }
}

resource acrPushFailures 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = {
  name: '${prefix}-${env}-alert-acr-push-failures'
  location: location
  tags: tags
  properties: {
    displayName: 'ACR push failures'
    description: 'Detects ACR push failures in diagnostic logs when ACR diagnostics are enabled.'
    severity: 3
    enabled: true
    scopes: [ logAnalytics.id ]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT5M'
    criteria: {
      allOf: [
        {
          query: 'ContainerRegistryRepositoryEvents | where OperationName has "Push" and ResultType !in ("Success", "Succeeded") | summarize count()'
          timeAggregation: 'Count'
          operator: 'GreaterThan'
          threshold: 0
          failingPeriods: {
            numberOfEvaluationPeriods: 1
            minFailingPeriodsToAlert: 1
          }
        }
      ]
    }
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
