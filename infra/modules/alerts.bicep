// =============================================================================
// alerts.bicep
// Production alert action group wiring for PagerDuty, Teams, and email.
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

@description('Log Analytics workspace resource id for scheduled query alerts.')
param logAnalyticsWorkspaceId string

@description('Application Insights component id for metric alert scopes.')
param appInsightsId string

@description('Email receivers: [{ name, emailAddress, useCommonAlertSchema }].')
param emailReceivers array = []

@description('PagerDuty Events API webhook URL. Empty disables PagerDuty receiver.')
@secure()
param pagerDutyWebhookUrl string = ''

@description('Microsoft Teams incoming webhook URL. Empty disables Teams receiver.')
@secure()
param teamsWebhookUrl string = ''

var actionGroupName = '${prefix}-${env}-ag-platform'

resource actionGroup 'Microsoft.Insights/actionGroups@2023-01-01' = {
  name: actionGroupName
  location: 'global'
  tags: tags
  properties: {
    groupShortName: take('${prefix}${env}ops', 12)
    enabled: true
    emailReceivers: [for receiver in emailReceivers: {
      name: receiver.name
      emailAddress: receiver.emailAddress
      useCommonAlertSchema: receiver.?useCommonAlertSchema ?? true
    }]
    webhookReceivers: concat(
      !empty(pagerDutyWebhookUrl) ? [
        {
          name: 'pagerduty'
          serviceUri: pagerDutyWebhookUrl
          useCommonAlertSchema: true
        }
      ] : [],
      !empty(teamsWebhookUrl) ? [
        {
          name: 'teams'
          serviceUri: teamsWebhookUrl
          useCommonAlertSchema: true
        }
      ] : []
    )
  }
}

var queryAlerts = [
  {
    name: 'slo-api-availability'
    displayName: 'SLO breach: API availability below 99.9%'
    severity: 1
    query: 'requests | where cloud_RoleName =~ "api" | summarize total=count(), failed=countif(success == false) | extend availability = iff(total == 0, 100.0, (todouble(total - failed) / todouble(total)) * 100.0) | where availability < 99.9'
    window: 'PT15M'
    frequency: 'PT5M'
  }
  {
    name: 'slo-api-p95-latency'
    displayName: 'SLO breach: API p95 latency above 500ms'
    severity: 2
    query: 'requests | where cloud_RoleName =~ "api" | summarize p95=percentile(duration, 95) | where p95 > 500'
    window: 'PT15M'
    frequency: 'PT5M'
  }
  {
    name: 'voice-ws-errors'
    displayName: 'Voice WebSocket error spike'
    severity: 2
    query: 'exceptions | where cloud_RoleName =~ "voice-agent" or operation_Name has "voice" | summarize count() | where count_ > 5'
    window: 'PT10M'
    frequency: 'PT5M'
  }
  {
    name: 'fraud-detection-errors'
    displayName: 'Fraud detection pipeline errors'
    severity: 2
    query: 'traces | where message has_any ("fraud", "FraudDetection") and severityLevel >= 3 | summarize count() | where count_ > 0'
    window: 'PT10M'
    frequency: 'PT5M'
  }
]

resource scheduledQueryAlerts 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = [for alert in queryAlerts: {
  name: '${prefix}-${env}-alert-${alert.name}'
  location: location
  tags: tags
  properties: {
    displayName: alert.displayName
    severity: alert.severity
    enabled: true
    scopes: [ logAnalyticsWorkspaceId ]
    evaluationFrequency: alert.frequency
    windowSize: alert.window
    criteria: {
      allOf: [
        {
          query: alert.query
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
    actions: {
      actionGroups: [ actionGroup.id ]
    }
  }
}]

resource availabilityMetricAlert 'Microsoft.Insights/metricAlerts@2018-03-01' = {
  name: '${prefix}-${env}-metric-availability-test-failures'
  location: 'global'
  tags: tags
  properties: {
    description: 'Availability test failures indicate user-facing availability risk.'
    severity: 1
    enabled: true
    scopes: [ appInsightsId ]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT15M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          name: 'availabilityResultsFailed'
          metricName: 'availabilityResults/failed'
          operator: 'GreaterThan'
          threshold: 0
          timeAggregation: 'Count'
          criterionType: 'StaticThresholdCriterion'
        }
      ]
    }
    actions: [
      {
        actionGroupId: actionGroup.id
      }
    ]
  }
}

output actionGroupId string = actionGroup.id
output alertRuleNames array = [for alert in queryAlerts: '${prefix}-${env}-alert-${alert.name}']
