// Multi-region deployment helper for active-active or active-passive Front Door routing.
targetScope = 'resourceGroup'

@description('Resource name prefix.')
param prefix string = 'fsi'

@description('Environment name.')
@allowed([ 'prod', 'staging', 'dev' ])
param env string = 'prod'

@description('Primary Azure region.')
param primaryLocation string = 'eastus2'

@description('Secondary Azure region.')
param secondaryLocation string = 'westeurope'

@description('Traffic mode. ActivePassive gives secondary lower priority; ActiveActive uses latency and equal priority.')
@allowed([ 'ActiveActive', 'ActivePassive' ])
param mode string = 'ActivePassive'

@description('Primary origin host name, e.g. Container Apps or regional gateway FQDN.')
param primaryOriginHostName string

@description('Secondary origin host name.')
param secondaryOriginHostName string

@description('Resource tags.')
param tags object = {
  project: 'insurance-domain-fsi'
  platform: 'v2.0'
  environment: env
}

var safePrefix = replace(prefix, '-', '')

resource profile 'Microsoft.Cdn/profiles@2024-02-01' = {
  name: '${prefix}-${env}-mr-afd'
  location: 'global'
  tags: union(tags, { primaryLocation: primaryLocation, secondaryLocation: secondaryLocation })
  sku: { name: 'Standard_AzureFrontDoor' }
}

resource endpoint 'Microsoft.Cdn/profiles/afdEndpoints@2024-02-01' = {
  parent: profile
  name: '${safePrefix}-${env}-mr'
  location: 'global'
  properties: { enabledState: 'Enabled' }
}

resource originGroup 'Microsoft.Cdn/profiles/originGroups@2024-02-01' = {
  parent: profile
  name: 'regional-apps'
  properties: {
    loadBalancingSettings: {
      sampleSize: 4
      successfulSamplesRequired: 3
      additionalLatencyInMilliseconds: mode == 'ActiveActive' ? 50 : 0
    }
    healthProbeSettings: {
      probePath: '/health'
      probeRequestType: 'GET'
      probeProtocol: 'Https'
      probeIntervalInSeconds: 60
    }
    sessionAffinityState: 'Disabled'
  }
}

resource primaryOrigin 'Microsoft.Cdn/profiles/originGroups/origins@2024-02-01' = {
  parent: originGroup
  name: 'primary-${replace(primaryLocation, ' ', '')}'
  properties: {
    hostName: primaryOriginHostName
    originHostHeader: primaryOriginHostName
    httpPort: 80
    httpsPort: 443
    priority: 1
    weight: 1000
    enabledState: 'Enabled'
  }
}

resource secondaryOrigin 'Microsoft.Cdn/profiles/originGroups/origins@2024-02-01' = {
  parent: originGroup
  name: 'secondary-${replace(secondaryLocation, ' ', '')}'
  properties: {
    hostName: secondaryOriginHostName
    originHostHeader: secondaryOriginHostName
    httpPort: 80
    httpsPort: 443
    priority: mode == 'ActiveActive' ? 1 : 2
    weight: mode == 'ActiveActive' ? 1000 : 100
    enabledState: 'Enabled'
  }
}

resource route 'Microsoft.Cdn/profiles/afdEndpoints/routes@2024-02-01' = {
  parent: endpoint
  name: 'default-route'
  properties: {
    originGroup: { id: originGroup.id }
    supportedProtocols: [ 'Https' ]
    patternsToMatch: [ '/*' ]
    forwardingProtocol: 'HttpsOnly'
    linkToDefaultDomain: 'Enabled'
    httpsRedirect: 'Enabled'
    enabledState: 'Enabled'
  }
}

output frontDoorEndpointHostName string = endpoint.properties.hostName
output primaryRegion string = primaryLocation
output secondaryRegion string = secondaryLocation
output routingMode string = mode
