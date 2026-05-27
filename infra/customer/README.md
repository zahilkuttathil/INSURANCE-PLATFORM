# Customer self-service deployment

This template is for customer-managed Azure subscriptions, hybrid labs, or on-prem integration validation. It deploys a minimal Container Apps stamp with Log Analytics and Application Insights.

```powershell
az group create -n rg-fsi-customer -l eastus
az deployment group create -g rg-fsi-customer -f infra\customer\template_bicep\main.bicep -p infra\customer\template_bicep\main.bicepparam
```

Provide customer-approved image references for production use, configure private networking as required, and connect identity/secrets to the customer tenant before processing real data.
