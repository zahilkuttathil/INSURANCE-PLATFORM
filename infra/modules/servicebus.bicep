// =============================================================================
// servicebus.bicep
// Queue-driven claims workflow with environment-tiered Service Bus namespace.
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

@description('Principal IDs granted Azure Service Bus Data Sender.')
param senderPrincipalIds array = []

@description('Principal IDs granted Azure Service Bus Data Receiver.')
param receiverPrincipalIds array = []

var namespaceName = '${prefix}-${env}-sb-${uniqueString(resourceGroup().id)}'
var queueNames = [
  'claim-ingest'
  'claim-decisioned'
  'payment-events'
  'webhook-deliveries'
]
var poisonQueueName = 'poison-messages'
var skuName = env == 'prod' ? 'Premium' : env == 'dev' ? 'Basic' : 'Standard'
var supportsAutoForward = skuName != 'Basic'
var dataSenderRoleDefinitionId = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '69a216fc-b8fb-44d8-bc22-1f3c2cd27a39')
var dataReceiverRoleDefinitionId = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4f6d3b9b-027b-4f4c-9142-0e5a2a2247e0')

resource serviceBus 'Microsoft.ServiceBus/namespaces@2024-01-01' = {
  name: namespaceName
  location: location
  tags: tags
  sku: union({
    name: skuName
    tier: skuName
  }, skuName == 'Premium' ? { capacity: 1 } : {})
  properties: {
    minimumTlsVersion: '1.2'
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: false
  }
}

resource poisonQueue 'Microsoft.ServiceBus/namespaces/queues@2024-01-01' = {
  parent: serviceBus
  name: poisonQueueName
  properties: {
    lockDuration: 'PT1M'
    maxSizeInMegabytes: skuName == 'Premium' ? 1024 : 1024
    requiresDuplicateDetection: false
    requiresSession: false
    defaultMessageTimeToLive: 'P30D'
    deadLetteringOnMessageExpiration: true
    maxDeliveryCount: 10
  }
}

resource queues 'Microsoft.ServiceBus/namespaces/queues@2024-01-01' = [for queueName in queueNames: {
  parent: serviceBus
  name: queueName
  properties: union({
    lockDuration: 'PT1M'
    maxSizeInMegabytes: skuName == 'Premium' ? 1024 : 1024
    requiresDuplicateDetection: false
    requiresSession: false
    defaultMessageTimeToLive: 'P14D'
    deadLetteringOnMessageExpiration: true
    maxDeliveryCount: 10
  }, supportsAutoForward ? {
    forwardDeadLetteredMessagesTo: poisonQueueName
  } : {})
  dependsOn: [
    poisonQueue
  ]
}]

resource senderAssignments 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for principalId in senderPrincipalIds: {
  name: guid(serviceBus.id, principalId, 'servicebus-data-sender')
  scope: serviceBus
  properties: {
    roleDefinitionId: dataSenderRoleDefinitionId
    principalId: principalId
    principalType: 'ServicePrincipal'
  }
}]

resource receiverAssignments 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for principalId in receiverPrincipalIds: {
  name: guid(serviceBus.id, principalId, 'servicebus-data-receiver')
  scope: serviceBus
  properties: {
    roleDefinitionId: dataReceiverRoleDefinitionId
    principalId: principalId
    principalType: 'ServicePrincipal'
  }
}]

output serviceBusNamespaceId string = serviceBus.id
output serviceBusNamespaceName string = serviceBus.name
output serviceBusEndpoint string = 'sb://${serviceBus.name}.servicebus.windows.net/'
output serviceBusSku string = skuName
output queues array = queueNames
output poisonQueueName string = poisonQueue.name
