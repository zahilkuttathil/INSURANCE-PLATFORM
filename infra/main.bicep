// =============================================================================
// main.bicep
// Top-level subscription-scoped template for Insurance Domain FSI Platform v2.0.
// Phase 3 adds KEDA scaling, Service Bus queues, disaster recovery,
// budgets, audit policy, and blue/green-ready Container Apps.
// =============================================================================

targetScope = 'subscription'

@description('Resource name prefix (lowercase, 2-8 chars).')
@minLength(2)
@maxLength(8)
param prefix string = 'fsi'

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Azure region.')
param location string = 'eastus'

@description('Resource tags applied to all resources.')
param tags object = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  managedBy: 'bicep'
  environment: env
}

@description('PostgreSQL administrator login.')
param postgresAdminLogin string = 'fsiadmin'

@description('PostgreSQL administrator password.')
@secure()
param postgresAdminPassword string

@description('Container image refs per service. Use placeholder mcr.io/hello-world for first deploy.')
param images object = {
  api: 'mcr.microsoft.com/k8se/quickstart:latest'
  frontend: 'mcr.microsoft.com/k8se/quickstart:latest'
  claimsFunction: 'mcr.microsoft.com/k8se/quickstart:latest'
  voiceAgent: 'mcr.microsoft.com/k8se/quickstart:latest'
}

@description('PostgreSQL SKU per env.')
param postgresSku object = {
  name: 'Standard_B1ms'
  tier: 'Burstable'
}

@description('Whether to enable Key Vault purge protection (recommended true for prod).')
param keyVaultPurgeProtection bool = false

@description('Enable VNet-integrated private endpoints for data services.')
param enablePrivateEndpoints bool = false

@description('Enable Azure Front Door Standard + WAF for public ingress.')
param enableFrontDoor bool = false

@description('Native PostgreSQL backup retention in days.')
@minValue(7)
@maxValue(35)
param postgresBackupRetentionDays int = 7

@description('Enable Cosmos DB continuous backup.')
param enableCosmosContinuousBackup bool = false

@description('Enable production disaster recovery replicas in the paired region.')
param enableGeoReplication bool = false

@description('Paired Azure region for disaster recovery replicas.')
param pairedRegion string = 'westus'

@description('Budget notification recipients. Replace placeholder in production parameterization.')
param budgetContactEmails array = [
  'ops-team@example.com'
]

@description('Alert email receivers for production action groups. Each item: { name, emailAddress, useCommonAlertSchema }.')
param alertEmailReceivers array = []

@description('PagerDuty Events API webhook URL for alert action group. Empty disables PagerDuty notifications.')
@secure()
param pagerDutyWebhookUrl string = ''

@description('Microsoft Teams incoming webhook URL for alert action group. Empty disables Teams notifications.')
@secure()
param teamsWebhookUrl string = ''

@description('Enable Azure Load Testing resource and plan storage.')
param enableLoadTesting bool = false

@description('Tenant definitions to provision through modules/tenants.bicep. Each item requires tenantId and can override images/services.')
param tenantDefinitions array = []

var rgName = '${prefix}-${env}-rg'
var appServices = [
  'api'
  'frontend'
  'claims-function'
  'voice-agent'
]
var isProd = env == 'prod'
var containerCpu = isProd ? '2.0' : '0.5'
var containerMemory = isProd ? '4.0Gi' : '1.0Gi'
var prodRevisionMode = isProd ? 'Multiple' : 'Single'
var apiScaleRules = [
  {
    name: 'api-http-concurrency'
    http: {
      metadata: {
        concurrentRequests: '50'
      }
    }
  }
]
var frontendScaleRules = [
  {
    name: 'frontend-http-concurrency'
    http: {
      metadata: {
        concurrentRequests: '100'
      }
    }
  }
]
var claimsFunctionScaleRules = [
  {
    name: 'claim-ingest-servicebus'
    custom: {
      type: 'azure-servicebus'
      identity: identity.outputs.identities['claims-function'].identityId
      metadata: {
        namespace: serviceBus.outputs.serviceBusNamespaceName
        queueName: 'claim-ingest'
        messageCount: '10'
      }
    }
  }
]
var voiceAgentScaleRules = [
  {
    name: 'voice-agent-http-concurrency'
    http: {
      metadata: {
        concurrentRequests: '20'
      }
    }
  }
]
var monthlyBudgetAmount = env == 'prod' ? 5000 : env == 'staging' ? 1500 : 500

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: rgName
  location: location
  tags: tags
}

module identity 'modules/identity.bicep' = {
  scope: rg
  name: 'identity'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
  }
}

module monitoring 'modules/monitoring.bicep' = {
  scope: rg
  name: 'monitoring'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
  }
}

module alerts 'modules/alerts.bicep' = {
  scope: rg
  name: 'alerts'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    logAnalyticsWorkspaceId: monitoring.outputs.logAnalyticsId
    appInsightsId: monitoring.outputs.appInsightsId
    emailReceivers: alertEmailReceivers
    pagerDutyWebhookUrl: pagerDutyWebhookUrl
    teamsWebhookUrl: teamsWebhookUrl
  }
}

module network 'modules/network.bicep' = if (enablePrivateEndpoints) {
  scope: rg
  name: 'network'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
  }
}

module keyVault 'modules/keyvault.bicep' = {
  scope: rg
  name: 'keyvault'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    enablePurgeProtection: keyVaultPurgeProtection
    accessPrincipalIds: [
      identity.outputs.identities.api.principalId
      identity.outputs.identities['claims-function'].principalId
      identity.outputs.identities['voice-agent'].principalId
    ]
  }
}

module acr 'modules/acr.bicep' = {
  scope: rg
  name: 'acr'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    pullPrincipalIds: [for serviceName in appServices: identity.outputs.identities[serviceName].principalId]
  }
}

module cosmos 'modules/cosmos.bicep' = {
  scope: rg
  name: 'cosmos'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    dataContributorPrincipalIds: [
      identity.outputs.identities.api.principalId
      identity.outputs.identities['claims-function'].principalId
    ]
    logAnalyticsWorkspaceId: monitoring.outputs.logAnalyticsId
    enableContinuousBackup: enableCosmosContinuousBackup
    geoReplicaLocations: enableGeoReplication ? [
      {
        locationName: pairedRegion
        failoverPriority: 1
        isZoneRedundant: true
      }
    ] : []
  }
}

module postgres 'modules/postgres.bicep' = {
  scope: rg
  name: 'postgres'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    administratorLogin: postgresAdminLogin
    administratorPassword: postgresAdminPassword
    skuName: postgresSku.name
    skuTier: postgresSku.tier
    backupRetentionDays: postgresBackupRetentionDays
    logAnalyticsWorkspaceId: monitoring.outputs.logAnalyticsId
  }
}

module storage 'modules/storage.bicep' = {
  scope: rg
  name: 'storage'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    skuName: env == 'prod' ? 'Standard_RAGRS' : 'Standard_LRS'
    blobDataPrincipalIds: [
      identity.outputs.identities.api.principalId
      identity.outputs.identities['claims-function'].principalId
    ]
    queueDataPrincipalIds: [ identity.outputs.identities['claims-function'].principalId ]
    logAnalyticsWorkspaceId: monitoring.outputs.logAnalyticsId
  }
}

module serviceBus 'modules/servicebus.bicep' = {
  scope: rg
  name: 'servicebus'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    senderPrincipalIds: [
      identity.outputs.identities.api.principalId
      identity.outputs.identities['claims-function'].principalId
    ]
    receiverPrincipalIds: [
      identity.outputs.identities['claims-function'].principalId
    ]
  }
}

module backups 'modules/backup.bicep' = {
  scope: rg
  name: 'backup-policy'
  params: {
    env: env
    postgresBackupRetentionDays: postgresBackupRetentionDays
    cosmosContinuousBackup: enableCosmosContinuousBackup
  }
}

module geoReplication 'modules/geo_replication.bicep' = if (enableGeoReplication) {
  scope: rg
  name: 'geo-replication'
  params: {
    prefix: prefix
    env: env
    location: location
    pairedLocation: pairedRegion
    tags: tags
    sourcePostgresServerId: postgres.outputs.postgresServerId
    skuName: postgresSku.name
    skuTier: postgresSku.tier
    cosmosAccountId: cosmos.outputs.cosmosAccountId
  }
}

module monthlyBudget 'modules/budgets.bicep' = {
  name: 'monthly-budget'
  params: {
    prefix: prefix
    env: env
    amount: monthlyBudgetAmount
    contactEmails: budgetContactEmails
  }
}

module loadTest 'modules/loadtest.bicep' = if (enableLoadTesting) {
  scope: rg
  name: 'loadtest'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    appInsightsId: monitoring.outputs.appInsightsId
    storageAccountName: storage.outputs.storageAccountName
  }
}

module auditLogs 'modules/audit_logs.bicep' = {
  name: 'audit-logs'
  params: {
    prefix: prefix
    env: env
    logAnalyticsWorkspaceId: monitoring.outputs.logAnalyticsId
  }
}

module azurePolicy 'modules/azure_policy.bicep' = {
  name: 'azure-policy'
  params: {
    prefix: prefix
    env: env
    location: location
  }
}

module privateEndpoints 'modules/private_endpoints.bicep' = if (enablePrivateEndpoints) {
  scope: rg
  name: 'private-endpoints'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    vnetId: network!.outputs.vnetId
    privateEndpointSubnetId: network!.outputs.privateEndpointSubnetId
    postgresServerId: postgres.outputs.postgresServerId
    cosmosAccountId: cosmos.outputs.cosmosAccountId
    storageAccountId: storage.outputs.storageAccountId
  }
}

module secrets 'modules/secrets.bicep' = {
  scope: rg
  name: 'secrets'
  params: {
    keyVaultName: keyVault.outputs.keyVaultName
    postgresAdminPassword: postgresAdminPassword
    postgresFqdn: postgres.outputs.postgresFqdn
    postgresDatabase: postgres.outputs.postgresDatabaseName
    postgresAdminLogin: postgres.outputs.postgresAdminLogin
    cosmosAccountName: cosmos.outputs.cosmosAccountName
    storageAccountName: storage.outputs.storageAccountName
    appInsightsConnectionString: monitoring.outputs.appInsightsConnectionString
  }
}

module apiApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-api'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: true
    logAnalyticsCustomerId: monitoring.outputs.logAnalyticsCustomerId
    logAnalyticsSharedKey: monitoring.outputs.logAnalyticsSharedKey
    infrastructureSubnetId: enablePrivateEndpoints ? network!.outputs.caeSubnetId : ''
    serviceName: 'api'
    image: images.api
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 8000
    external: true
    minReplicas: isProd ? 2 : 1
    maxReplicas: isProd ? 20 : 5
    cpu: containerCpu
    memory: containerMemory
    scaleRules: apiScaleRules
    activeRevisionsMode: prodRevisionMode
    userAssignedIdentityId: identity.outputs.identities.api.identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'POSTGRES_HOST', value: postgres.outputs.postgresFqdn }
      { name: 'POSTGRES_DB', value: postgres.outputs.postgresDatabaseName }
      { name: 'COSMOS_ENDPOINT', value: cosmos.outputs.cosmosEndpoint }
      { name: 'COSMOS_DB', value: cosmos.outputs.cosmosDatabaseName }
      { name: 'STORAGE_BLOB_ENDPOINT', value: storage.outputs.blobEndpoint }
      { name: 'STORAGE_QUEUE_ENDPOINT', value: storage.outputs.queueEndpoint }
      { name: 'SERVICEBUS_NAMESPACE', value: serviceBus.outputs.serviceBusNamespaceName }
      { name: 'SERVICEBUS_ENDPOINT', value: serviceBus.outputs.serviceBusEndpoint }
      { name: 'KEYVAULT_URI', value: keyVault.outputs.keyVaultUri }
      { name: 'AZURE_CLIENT_ID', value: identity.outputs.identities.api.clientId }
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: monitoring.outputs.appInsightsConnectionString }
    ]
    secretRefs: [
      { name: 'POSTGRES_PASSWORD', keyVaultUrl: '${keyVault.outputs.keyVaultUri}secrets/postgres-admin-password' }
    ]
  }
  dependsOn: [ secrets ]
}

module frontendApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-frontend'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: false
    serviceName: 'frontend'
    image: images.frontend
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 3000
    external: true
    minReplicas: isProd ? 2 : 1
    maxReplicas: isProd ? 10 : 3
    cpu: containerCpu
    memory: containerMemory
    scaleRules: frontendScaleRules
    activeRevisionsMode: prodRevisionMode
    userAssignedIdentityId: identity.outputs.identities.frontend.identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'NEXT_PUBLIC_API_URL', value: 'https://${apiApp.outputs.appFqdn}' }
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: monitoring.outputs.appInsightsConnectionString }
    ]
    secretRefs: []
  }
}

module claimsFunctionApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-claims-function'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: false
    serviceName: 'claims-function'
    image: images.claimsFunction
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 80
    external: false
    minReplicas: 1
    maxReplicas: 30
    cpu: containerCpu
    memory: containerMemory
    scaleRules: claimsFunctionScaleRules
    activeRevisionsMode: prodRevisionMode
    userAssignedIdentityId: identity.outputs.identities['claims-function'].identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'STORAGE_QUEUE_ENDPOINT', value: storage.outputs.queueEndpoint }
      { name: 'SERVICEBUS_NAMESPACE', value: serviceBus.outputs.serviceBusNamespaceName }
      { name: 'CLAIM_INGEST_QUEUE', value: 'claim-ingest' }
      { name: 'CLAIM_DECISIONED_QUEUE', value: 'claim-decisioned' }
      { name: 'COSMOS_ENDPOINT', value: cosmos.outputs.cosmosEndpoint }
      { name: 'AZURE_CLIENT_ID', value: identity.outputs.identities['claims-function'].clientId }
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: monitoring.outputs.appInsightsConnectionString }
    ]
    secretRefs: []
  }
}

module voiceAgentApp 'modules/containerapps.bicep' = {
  scope: rg
  name: 'app-voice-agent'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    createEnvironment: false
    serviceName: 'voice-agent'
    image: images.voiceAgent
    acrLoginServer: acr.outputs.acrLoginServer
    targetPort: 8001
    external: true
    minReplicas: 1
    maxReplicas: 10
    cpu: containerCpu
    memory: containerMemory
    scaleRules: voiceAgentScaleRules
    activeRevisionsMode: prodRevisionMode
    userAssignedIdentityId: identity.outputs.identities['voice-agent'].identityId
    envVars: [
      { name: 'ENVIRONMENT', value: env }
      { name: 'API_URL', value: 'https://${apiApp.outputs.appFqdn}' }
      { name: 'AZURE_CLIENT_ID', value: identity.outputs.identities['voice-agent'].clientId }
      { name: 'KEYVAULT_URI', value: keyVault.outputs.keyVaultUri }
      { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: monitoring.outputs.appInsightsConnectionString }
    ]
    secretRefs: []
  }
}

module tenantApps 'modules/tenants.bicep' = [for (tenant, i) in tenantDefinitions: {
  scope: rg
  name: 'tenant-${i}'
  params: {
    tenantId: tenant.tenantId
    prefix: prefix
    env: env
    location: location
    tags: tags
    containerAppsEnvironmentId: apiApp.outputs.environmentId
    acrLoginServer: acr.outputs.acrLoginServer
    userAssignedIdentityId: identity.outputs.identities.api.identityId
    keyVaultUri: keyVault.outputs.keyVaultUri
    storageAccountName: storage.outputs.storageAccountName
    cosmosAccountName: cosmos.outputs.cosmosAccountName
    cosmosDatabaseName: cosmos.outputs.cosmosDatabaseName
    images: tenant.?images ?? {
      api: images.api
      claimsFunction: images.claimsFunction
    }
    services: tenant.?services ?? [
      {
        name: 'api'
        imageKey: 'api'
        targetPort: 8000
        external: false
      }
      {
        name: 'claims-function'
        imageKey: 'claimsFunction'
        targetPort: 80
        external: false
      }
    ]
  }
}]

module frontDoor 'modules/frontdoor.bicep' = if (enableFrontDoor) {
  scope: rg
  name: 'frontdoor'
  params: {
    prefix: prefix
    env: env
    location: location
    tags: tags
    frontendFqdn: frontendApp.outputs.appFqdn
    apiFqdn: apiApp.outputs.appFqdn
  }
}

output resourceGroupName string = rg.name
output acrLoginServer string = acr.outputs.acrLoginServer
output keyVaultUri string = keyVault.outputs.keyVaultUri
output appInsightsName string = monitoring.outputs.appInsightsName
output cosmosEndpoint string = cosmos.outputs.cosmosEndpoint
output postgresFqdn string = postgres.outputs.postgresFqdn
output storageAccountName string = storage.outputs.storageAccountName
output serviceBusNamespaceName string = serviceBus.outputs.serviceBusNamespaceName
output serviceBusSku string = serviceBus.outputs.serviceBusSku
output budgetName string = monthlyBudget.outputs.budgetName
output geoReplicationPairedRegion string = enableGeoReplication ? geoReplication!.outputs.pairedRegion : ''
output apiFqdn string = apiApp.outputs.appFqdn
output frontendFqdn string = frontendApp.outputs.appFqdn
output voiceAgentFqdn string = voiceAgentApp.outputs.appFqdn
output apiIdentityClientId string = identity.outputs.identities.api.clientId
output frontendIdentityClientId string = identity.outputs.identities.frontend.clientId
output claimsFunctionIdentityClientId string = identity.outputs.identities['claims-function'].clientId
output voiceAgentIdentityClientId string = identity.outputs.identities['voice-agent'].clientId
output frontDoorEndpointHostName string = enableFrontDoor ? frontDoor!.outputs.frontDoorEndpointHostName : ''
output alertActionGroupId string = alerts.outputs.actionGroupId
output loadTestName string = enableLoadTesting ? loadTest!.outputs.loadTestName : ''
