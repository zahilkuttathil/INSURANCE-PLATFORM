targetScope = 'resourceGroup'

@description('Customer deployment prefix.')
param prefix string = 'fsi-cust'

@description('Deployment location.')
param location string = resourceGroup().location

@description('Container image for the API service.')
param apiImage string

@description('Container image for the frontend service.')
param frontendImage string

@description('Tags.')
param tags object = { solution: 'insurance-domain-fsi-customer' }

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: '${prefix}-law'
  location: location
  tags: tags
  properties: { sku: { name: 'PerGB2018' }, retentionInDays: 30 }
}

resource appi 'Microsoft.Insights/components@2020-02-02' = {
  name: '${prefix}-appi'
  location: location
  tags: tags
  kind: 'web'
  properties: { Application_Type: 'web', WorkspaceResourceId: logs.id }
}

resource env 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: '${prefix}-cae'
  location: location
  tags: tags
  properties: { appLogsConfiguration: { destination: 'log-analytics', logAnalyticsConfiguration: { customerId: logs.properties.customerId, sharedKey: logs.listKeys().primarySharedKey } } }
}

resource api 'Microsoft.App/containerApps@2024-03-01' = {
  name: '${prefix}-api'
  location: location
  tags: tags
  properties: {
    managedEnvironmentId: env.id
    configuration: { ingress: { external: true, targetPort: 8000 } }
    template: { containers: [ { name: 'api', image: apiImage, env: [ { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: appi.properties.ConnectionString } ], resources: { cpu: json('0.5'), memory: '1Gi' } } ], scale: { minReplicas: 1, maxReplicas: 3 } }
  }
}

resource frontend 'Microsoft.App/containerApps@2024-03-01' = {
  name: '${prefix}-frontend'
  location: location
  tags: tags
  properties: {
    managedEnvironmentId: env.id
    configuration: { ingress: { external: true, targetPort: 3000 } }
    template: { containers: [ { name: 'frontend', image: frontendImage, env: [ { name: 'NEXT_PUBLIC_API_URL', value: 'https://${api.properties.configuration.ingress.fqdn}' } ], resources: { cpu: json('0.5'), memory: '1Gi' } } ], scale: { minReplicas: 1, maxReplicas: 3 } }
  }
}

output apiUrl string = 'https://${api.properties.configuration.ingress.fqdn}'
output frontendUrl string = 'https://${frontend.properties.configuration.ingress.fqdn}'
