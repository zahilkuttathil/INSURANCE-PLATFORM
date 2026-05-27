// =============================================================================
// loadtest.bicep
// Azure Load Testing resource and storage container for versioned test plans.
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

@description('Optional Application Insights component id associated with test telemetry.')
param appInsightsId string = ''

@description('Storage account name used to store load test plans and baselines.')
param storageAccountName string

var loadTestName = '${prefix}-${env}-loadtest'

resource loadTest 'Microsoft.LoadTestService/loadTests@2022-12-01' = {
  name: loadTestName
  location: location
  tags: union(tags, {
    environment: env
    purpose: 'prod-mirror-load-testing'
  })
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    description: 'Insurance Domain FSI production-mirror load testing resource for list-claims, adjudicate, MCP discovery, and concurrent voice WebSocket plans.'
  }
}

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' existing = {
  name: storageAccountName
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' existing = {
  parent: storage
  name: 'default'
}

resource planContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  parent: blobService
  name: 'loadtest-plans'
  properties: {
    publicAccess: 'None'
    metadata: {
      managedBy: 'bicep'
      appInsightsId: empty(appInsightsId) ? 'not-linked' : appInsightsId
      testPlans: 'list-claims,adjudicate,mcp-discover,voice-ws-concurrent'
    }
  }
}

output loadTestName string = loadTest.name
output loadTestId string = loadTest.id
output planContainerName string = planContainer.name
