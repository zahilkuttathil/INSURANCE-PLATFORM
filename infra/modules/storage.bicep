// =============================================================================
// storage.bicep
// Provisions a Storage Account with blob containers and queues.
//
// Inputs:
//   prefix, env, location, tags
//   skuName               - e.g. Standard_LRS
//   blobContainers        - array of container names
//   queues                - array of queue names
//   blobDataPrincipalIds  - principals to grant Storage Blob Data Contributor
//   queueDataPrincipalIds - principals to grant Storage Queue Data Contributor
// Outputs:
//   storageAccountId
//   storageAccountName
//   blobEndpoint
//   queueEndpoint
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

@description('Storage SKU.')
@allowed([ 'Standard_LRS', 'Standard_ZRS', 'Standard_GRS' ])
param skuName string = 'Standard_LRS'

@description('Blob containers to create.')
param blobContainers array = [
  'documents'
  'claim-attachments'
  'policy-docs'
  'rag-index'
]

@description('Queues to create.')
param queues array = [
  'claim-events'
  'policy-events'
  'voice-transcripts'
]

@description('Principals granted Storage Blob Data Contributor.')
param blobDataPrincipalIds array = []

@description('Principals granted Storage Queue Data Contributor.')
param queueDataPrincipalIds array = []

// Storage account names: 3-24 chars, lowercase alphanumeric only.
// uniqueString returns 13 chars + prefix/env (>=4) + 'st' (2) → always ≥19 chars.
#disable-next-line BCP334
var storageAccountName = toLower(take(replace('${prefix}${env}st${uniqueString(resourceGroup().id)}', '-', ''), 24))

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  #disable-next-line BCP334
  name: storageAccountName
  location: location
  tags: tags
  sku: {
    name: skuName
  }
  kind: 'StorageV2'
  properties: {
    accessTier: 'Hot'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: true
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    publicNetworkAccess: 'Enabled'
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'AzureServices'
    }
  }
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: storage
  name: 'default'
  properties: {
    deleteRetentionPolicy: {
      enabled: true
      days: 7
    }
  }
}

resource blobContainerResources 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = [for c in blobContainers: {
  parent: blobService
  name: c
  properties: {
    publicAccess: 'None'
  }
}]

resource queueService 'Microsoft.Storage/storageAccounts/queueServices@2023-05-01' = {
  parent: storage
  name: 'default'
  properties: {}
}

resource queueResources 'Microsoft.Storage/storageAccounts/queueServices/queues@2023-05-01' = [for q in queues: {
  parent: queueService
  name: q
  properties: {}
}]

// Storage Blob Data Contributor: ba92f5b4-2d11-453d-a403-e96b0029c9fe
var blobContributorRoleId = 'ba92f5b4-2d11-453d-a403-e96b0029c9fe'

// Storage Queue Data Contributor: 974c5e8b-45b9-4653-ba55-5f855dd0fb88
var queueContributorRoleId = '974c5e8b-45b9-4653-ba55-5f855dd0fb88'

resource blobAssignments 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for principalId in blobDataPrincipalIds: {
  name: guid(storage.id, principalId, blobContributorRoleId)
  scope: storage
  properties: {
    principalId: principalId
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', blobContributorRoleId)
    principalType: 'ServicePrincipal'
  }
}]

resource queueAssignments 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for principalId in queueDataPrincipalIds: {
  name: guid(storage.id, principalId, queueContributorRoleId)
  scope: storage
  properties: {
    principalId: principalId
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', queueContributorRoleId)
    principalType: 'ServicePrincipal'
  }
}]

output storageAccountId string = storage.id
output storageAccountName string = storage.name
output blobEndpoint string = storage.properties.primaryEndpoints.blob
output queueEndpoint string = storage.properties.primaryEndpoints.queue
