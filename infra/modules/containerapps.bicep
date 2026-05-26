// =============================================================================
// containerapps.bicep
// Provisions a Container Apps Environment plus a single Container App.
// Designed to be invoked once per service (api, frontend, claims-function, voice-agent).
//
// Inputs:
//   prefix, env, location, tags
//   environmentName             - shared CAE name (if exists, reuse)
//   logAnalyticsCustomerId      - Log Analytics workspaceId for CAE
//   logAnalyticsSharedKey       - @secure() shared key for CAE
//   createEnvironment           - if true, deploy the CAE in this module
//   serviceName                 - app name (e.g. 'api')
//   image                       - full container image ref incl. tag
//   acrLoginServer              - ACR login server for managed identity pull
//   targetPort                  - ingress port
//   external                    - external ingress
//   minReplicas / maxReplicas
//   cpu / memory                - e.g. '0.5' / '1.0Gi'
//   envVars                     - array of { name, value } (non-secret)
//   secretRefs                  - array of { name, keyVaultUrl } (mounted as env via KV reference)
//   userAssignedIdentityId      - resource id of UAMI for KV + ACR pull
// Outputs:
//   environmentId
//   appId
//   appFqdn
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

@description('Non-secret environment variables.')
param envVars array = []

@description('Secret refs as { name, keyVaultUrl }. Mounted as env vars sourced from Key Vault.')
param secretRefs array = []

@description('User-assigned managed identity resource id (for ACR pull + KV).')
param userAssignedIdentityId string

resource cae 'Microsoft.App/managedEnvironments@2024-03-01' = if (createEnvironment) {
  name: environmentName
  location: location
  tags: tags
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logAnalyticsCustomerId
        sharedKey: logAnalyticsSharedKey
      }
    }
    zoneRedundant: false
  }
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
  tags: tags
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${userAssignedIdentityId}': {}
    }
  }
  properties: {
    environmentId: environmentId
    configuration: {
      activeRevisionsMode: 'Single'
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
      secrets: secretsArray
    }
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
        rules: [
          {
            name: 'http-scaler'
            http: {
              metadata: {
                concurrentRequests: '50'
              }
            }
          }
        ]
      }
    }
  }
}

output environmentId string = environmentId
output appId string = app.id
output appName string = app.name
output appFqdn string = app.properties.configuration.ingress.fqdn
