// =============================================================================
// budgets.bicep
// Subscription-scope Azure Budget for monthly platform cost controls.
// =============================================================================

targetScope = 'subscription'

@description('Resource name prefix.')
param prefix string

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Monthly budget amount in USD.')
param amount int

@description('Budget notification email recipients.')
param contactEmails array

@description('Budget start date. Defaults to deployment month.')
param startDate string = utcNow('yyyy-MM-01')

var budgetName = '${prefix}-${env}-monthly-budget'

resource monthlyBudget 'Microsoft.Consumption/budgets@2023-11-01' = {
  name: budgetName
  properties: {
    category: 'Cost'
    amount: amount
    timeGrain: 'Monthly'
    timePeriod: {
      startDate: startDate
    }
    notifications: {
      actual80: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 80
        contactEmails: contactEmails
      }
      actual100: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 100
        contactEmails: contactEmails
      }
      forecast120: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 120
        thresholdType: 'Forecasted'
        contactEmails: contactEmails
      }
    }
  }
}

output budgetName string = monthlyBudget.name
output budgetAmount int = amount
