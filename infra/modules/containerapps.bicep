// =============================================================================
// containerapps.bicep
// Provisions a Container Apps Environment plus a single Container App.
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

@description('Container Apps Environment name.')
param environmentName string = '${prefix}-${env}-cae'

@description('Whether to create the Container Apps Environment in this module.')
param createEnvironment bool = false

@description('Log Analytics workspace customer id (required when createEnvironment=true).')
param logAnalyticsCustomerId string = ''

@description('Log Analytics shared key (required when createEnvironment=true).')
@secure()
param logAnalyticsSharedKey string = ''

@description('Optional infrastructure subnet id for VNet-integrated Container Apps Environment.')
param infrastructureSubnetId string = ''

@description('Service name (e.g. api, frontend).')
param serviceName string

@description('Container image ref.')
param image string

@description('ACR login server for ACR-authenticated pulls.')
param acrLoginServer string

@description('Ingress target port.')
param targetPort int = 8080

@description('External ingress?')
param external bool = true

@description('Min replicas.')
@minValue(0)
param minReplicas int = 1

@description('Max replicas.')
@minValue(1)
param maxReplicas int = 5

@description('CPU cores per replica.')
param cpu string = '0.5'

@description('Memory per replica.')
param memory string = '1.0Gi'

@description('Container App scale rules. Use HTTP or KEDA custom rules.')
param scaleRules array = []

@description('Revision mode. Prod uses Multiple to support blue/green and canary traffic.')
@allowed([ 'Single', 'Multiple' ])
param activeRevisionsMode string = 'Single'

@description('Non-secret environment variables.')
param envVars array = []

@description('Secret refs as { name, keyVaultUrl }. Mounted as env vars sourced from Key Vault.')
param secretRefs array = []

@description('User-assigned managed identity resource id (for ACR pull + optional KV refs).')
param userAssignedIdentityId string

resource cae 'Microsoft.App/managedEnvironments@2024-03-01' = if (createEnvironment) {
  name: environmentName
  location: location
  tags: tags
  properties: union({
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logAnalyticsCustomerId
        sharedKey: logAnalyticsSharedKey
      }
    }
    zoneRedundant: env == 'prod'
  }, !empty(infrastructureSubnetId) ? {
    vnetConfiguration: {
      infrastructureSubnetId: infrastructureSubnetId
      internal: env == 'prod'
    }
  } : {})
}

resource existingCae 'Microsoft.App/managedEnvironments@2024-03-01' existing = if (!createEnvironment) {
  name: environmentName
}

var environmentId = createEnvironment ? cae.id : existingCae.id
var secretsArray = [for s in secretRefs: {
  name: toLower(s.name)
  keyVaultUrl: s.keyVaultUrl
  identity: userAssignedIdentityId
}]
var secretEnvVars = [for s in secretRefs: {
  name: s.name
  secretRef: toLower(s.name)
}]

resource app 'Microsoft.App/containerApps@2024-03-01' = {
  name: '${prefix}-${env}-${serviceName}'
  location: location
  tags: union(tags, { service: serviceName })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${userAssignedIdentityId}': {}
    }
  }
  properties: {
    environmentId: environmentId
    configuration: union({
      activeRevisionsMode: activeRevisionsMode
      ingress: {
        external: external
        targetPort: targetPort
        transport: 'auto'
        allowInsecure: false
        traffic: [
          {
            latestRevision: true
            weight: 100
          }
        ]
      }
      registries: [
        {
          server: acrLoginServer
          identity: userAssignedIdentityId
        }
      ]
    }, length(secretsArray) > 0 ? { secrets: secretsArray } : {})
    template: {
      containers: [
        {
          name: serviceName
          image: image
          resources: {
            cpu: json(cpu)
            memory: memory
          }
          env: concat(envVars, secretEnvVars)
        }
      ]
      scale: {
        minReplicas: minReplicas
        maxReplicas: maxReplicas
        rules: scaleRules
      }
    }
  }
}

output environmentId string = environmentId
output appId string = app.id
output appName string = app.name
output appFqdn string = app.properties.configuration.ingress.fqdn
