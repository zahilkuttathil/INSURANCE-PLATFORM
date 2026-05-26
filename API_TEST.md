# API Test Script for Insurance-Claims

This script tests the deployed backend API endpoints.

## API Endpoints

### Base URL
```
https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io
```

### Available Endpoints

1. **Health Check**
   ```bash
   curl https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/
   ```

2. **Get Personas**
   ```bash
   curl https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/personas
   ```

3. **Get Config Status**
   ```bash
   curl https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/config/status
   ```

4. **List Applications**
   ```bash
   curl https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/applications
   ```

## PowerShell Test Commands

```powershell
# Test health endpoint
Invoke-WebRequest -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/" | Select-Object StatusCode, Content

# Test personas endpoint
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/personas" | ConvertTo-Json -Depth 3

# Test config status
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/config/status" | ConvertTo-Json

# Test applications list
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/applications" | ConvertTo-Json
```

## Frontend Configuration

The frontend needs to be configured with the backend API URL. Update the environment variable:

```bash
# For Container Apps, set the environment variable
azd env set NEXT_PUBLIC_API_URL https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io
```

Then redeploy the frontend:
```bash
azd deploy frontend
```
