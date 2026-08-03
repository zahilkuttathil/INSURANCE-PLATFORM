# Application Insights Integration Guide

## Overview
Your application is now configured to send all frontend and backend logs to Azure Application Insights (`<app-insights-name>`).

## What Gets Logged

### Frontend (Browser)
- **Page Views**: Every page navigation
- **Errors**: JavaScript errors, unhandled promise rejections
-**API Calls**: All fetch requests to your backend
- **Custom Events**: User interactions, button clicks
- **Performance**: Page load times, resource timings

### Backend (API) - Future Enhancement
- **HTTP Requests**: All API calls with response times
- **Exceptions**: Python exceptions and stack traces
- **Custom Traces**: Application-specific logging

## Querying Logs in Azure Portal

### 1. Access Application Insights
```bash
# Open in browser
az monitor app-insights component show --app <app-insights-name> --resource-group <resource-group> --query "appId" -o tsv | %{ "https://portal.azure.com/#@/resource/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/microsoft.insights/components/<app-insights-name>" }
```

Or navigate to: **Azure Portal → Resource Groups → <resource-group> → <app-insights-name>**

### 2. Query Frontend Errors

Go to **Logs** and run these queries:

#### All Exceptions (Last 24 hours)
```kusto
exceptions
| where timestamp > ago(24h)
| project timestamp, type, outerMessage, innermostMessage, operation_Name, client_Browser, client_OS
| order by timestamp desc
```

#### 404 and 500 Errors
```kusto
dependencies
| where timestamp > ago(24h)
| where resultCode in ("404", "500")
| project timestamp, name, target, resultCode, duration, data
| order by timestamp desc
```

#### Failed API Calls
```kusto
dependencies
| where timestamp > ago(24h)
| where success == false
| project timestamp, name, target, resultCode, duration, data, operation_Name
| order by timestamp desc
```

#### Custom Events
```kusto
customEvents
| where timestamp > ago(24h)
| project timestamp, name, customDimensions
| order by timestamp desc
```

#### Page Views with Performance
```kusto
pageViews
| where timestamp > ago(24h)
| project timestamp, name, url, duration, performanceBucket, client_Browser
| order by timestamp desc
```

#### Errors by User Agent
```kusto
exceptions
| where timestamp > ago(24h)
| summarize count() by client_Browser, type
| order by count_ desc
```

### 3. Query API Server Logs

#### HTTP Requests
```kusto
requests
| where timestamp > ago(24h)
| where cloud_RoleName == "api"
| project timestamp, name, url, resultCode, duration, success
| order by timestamp desc
```

#### Slow Requests (> 5 seconds)
```kusto
requests
| where timestamp > ago(24h)
| where duration > 5000
| project timestamp, name, url, duration, resultCode
| order by duration desc
```

#### Backend Exceptions
```kusto
exceptions
| where timestamp > ago(24h)
| where cloud_RoleName == "api"
| project timestamp, type, outerMessage, problemId, assembly
| order by timestamp desc
```

### 4. Correlation Between Frontend and Backend

```kusto
// Find a failing request
let failedOp = dependencies
| where timestamp > ago(1h)
| where resultCode == "500"
| take 1
| project operation_Id;
// Get all telemetry for that operation
union *
| where operation_Id in (failedOp)
| project timestamp, itemType, name, operation_Name, resultCode, message = coalesce(message, outerMessage, customDimensions.error)
| order by timestamp asc
```

## Viewing Live Metrics

1. Go to **Application Insights → Live Metrics**
2. See real-time:
   - Incoming requests
   - Outgoing dependencies
   - Overall health
   - Live exceptions

## Setting Up Alerts

### Example: Alert on 500 Errors

1. Go to **Alerts → Create → Alert rule**
2. **Condition**:
   ```kusto
   dependencies
   | where resultCode == "500"
   | summarize count()
   ```
3. **Threshold**: count > 5 in 5 minutes
4. **Action**: Email/SMS notification

## Custom Telemetry in Code

### Frontend Examples

```typescript
import { trackEvent, trackError, trackMetric } from '@/lib/appInsights';

// Track custom events
trackEvent('UserUploadedFile', {
  fileType: 'pdf',
  fileSize: 1024000,
  persona: 'underwriting'
});

// Track errors
try {
  // some code
} catch (error) {
  trackError(error as Error, {
    context: 'FileUpload',
    userId: userId
  });
}

// Track metrics
trackMetric('ProcessingTime', duration, {
  operation: 'extraction',
  documentType: 'aps'
});
```

### Backend Enhancement (To implement)

```python
# Add to requirements.txt
# opencensus-ext-azure

from opencensus.ext.azure.log_exporter import AzureLogHandler
import logging

# Configure logger
logger = logging.getLogger(__name__)
logger.addHandler(AzureLogHandler(
    connection_string='your-connection-string'
))

# Use it
logger.info("Processing application", extra={
    'custom_dimensions': {
        'app_id': app_id,
        'persona': persona
    }
})
```

## Deployment

After making code changes, deploy:

```powershell
# Install new dependencies
cd frontend
npm install

# Deploy frontend with Application Insights
cd ..
azd deploy frontend
```

## Troubleshooting

### No Data Appearing
1. Check connection string is set: `NEXT_PUBLIC_APPINSIGHTS_CONNECTION_STRING`
2. Wait 2-5 minutes for initial data ingestion
3. Check browser console for initialization errors

### Missing Dependencies
```powershell
cd frontend
npm install @microsoft/applicationinsights-web @microsoft/applicationinsights-react-js
```

## Cost Optimization

Application Insights pricing is based on data volume:
- First 5 GB/month: Free
- Additional data: ~$2.30/GB

To reduce costs:
- Filter out verbose page views
- Sample high-volume telemetry
- Set retention to 30-90 days
