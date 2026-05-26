# Quick API Test Commands

## API Endpoints

### Base URL
```
https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io
```

---

## PowerShell Commands

### 1. Health Check
```powershell
curl https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/
```

### 2. Get All Personas
```powershell
$response = Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/personas"
$response.personas | Format-Table id, name, enabled
```

### 3. Get Specific Persona
```powershell
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/personas/underwriting" | ConvertTo-Json
```

### 4. Check Configuration Status
```powershell
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/config/status" | ConvertTo-Json
```

### 5. List Applications
```powershell
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/applications"
```

### 6. Get Prompts
```powershell
Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/prompts"
```

---

## Test with Sample Data

### Upload a Test Application
```powershell
$form = @{
    persona_id = 'underwriting'
    application_data = '{"applicant_name": "John Test"}'
}

Invoke-RestMethod -Uri "https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io/api/applications" `
    -Method Post `
    -Form $form
```

---

## Monitoring Commands

### View Frontend Logs
```powershell
az containerapp logs show --name frontend --resource-group rg-dev --tail 50
```

### View Backend Logs
```powershell
az containerapp logs show --name api --resource-group rg-dev --tail 50
```

### Check Frontend Status
```powershell
az containerapp show --name frontend --resource-group rg-dev --query properties.runningStatus
```

### Check Backend Status
```powershell
az containerapp show --name api --resource-group rg-dev --query properties.runningStatus
```

---

## Quick Redeploy Commands

### Redeploy Both Services
```bash
azd up
```

### Redeploy Frontend Only
```bash
azd deploy frontend
```

### Redeploy Backend Only
```bash
azd deploy api
```

---

## Environment Configuration

### Set Backend Environment Variables
```bash
az containerapp update --name api --resource-group rg-dev --set-env-vars \
  AZURE_CONTENT_UNDERSTANDING_ENDPOINT=<endpoint> \
  AZURE_OPENAI_ENDPOINT=<endpoint> \
  AZURE_OPENAI_API_KEY=<key> \
  AZURE_OPENAI_DEPLOYMENT_NAME=<deployment>
```

### Set Frontend Environment Variables
```bash
az containerapp update --name frontend --resource-group rg-dev --set-env-vars \
  NEXT_PUBLIC_API_URL=https://api.jollysmoke-86eab778.eastus.azurecontainerapps.io
```

---

## Access Frontend

Open in browser:
```
https://frontend.jollysmoke-86eab778.eastus.azurecontainerapps.io/
```

---

## Troubleshooting

### If API returns errors:
1. Check configuration: `/api/config/status`
2. View logs: `az containerapp logs show`
3. Restart: `az containerapp revision restart`

### If frontend can't connect:
1. Verify NEXT_PUBLIC_API_URL is set
2. Check CORS settings in backend
3. Review frontend logs for connection errors
