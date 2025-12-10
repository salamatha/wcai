# Fix Langflow Server API Access

## Problem
Langflow is returning HTML instead of JSON for all API requests, even with valid API keys. This means Langflow server is misconfigured.

## Root Cause
Langflow server is redirecting API requests to the frontend. This happens when:
1. Langflow requires session-based authentication (cookies) instead of API keys
2. Langflow is configured to redirect unauthenticated requests
3. Environment variables are not set correctly

## Solution: Check Langflow Startup Configuration

### Step 1: Check How Langflow is Running

**If running with Docker:**
```bash
docker ps | grep langflow
docker inspect <container_id> | grep -i env
```

**If running directly:**
Check the command/script you used to start Langflow.

### Step 2: Set Required Environment Variables

Langflow needs these environment variables to allow API access:

```bash
# Allow API access without strict authentication
LANGFLOW_AUTO_LOGIN=True
LANGFLOW_SKIP_AUTH_AUTO_LOGIN=True

# Or if you want API key authentication to work:
LANGFLOW_AUTO_LOGIN=False
```

### Step 3: Restart Langflow with Correct Settings

**If using Docker:**
```bash
docker run -d \
  -p 7860:7860 \
  -e LANGFLOW_AUTO_LOGIN=True \
  -e LANGFLOW_SKIP_AUTH_AUTO_LOGIN=True \
  langflow/langflow:latest
```

**If running directly:**
```bash
export LANGFLOW_AUTO_LOGIN=True
export LANGFLOW_SKIP_AUTH_AUTO_LOGIN=True
langflow run
```

### Step 4: Test API Access

After restarting, test:
```powershell
$headers = @{'Content-Type'='application/json'}
$body = @{input_value='Hello'; input_type='chat'; output_type='chat'} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:7860/api/v1/run/a59431ef-abda-4869-b4be-a5bac294fee9" -Method Post -Headers $headers -Body $body
```

Should return JSON, not HTML.

## Alternative: Check Langflow UI for API Format

1. Open: http://localhost:7860
2. Open your flow
3. Click **"API Access"** or **"Code"** button
4. Look at the generated curl/Python code
5. **Copy the exact format** - it will show what works

## Quick Check: Langflow Version

Check your Langflow version:
```bash
langflow --version
```

Different versions handle API authentication differently. Newer versions (1.5+) require proper API key authentication.

## If Nothing Works

1. **Check Langflow logs** when you make an API request
2. **Check Langflow documentation**: https://docs.langflow.org/api-keys-and-authentication
3. **Try accessing**: http://localhost:7860/docs (Swagger UI) to test API directly
4. **Contact Langflow support** or check GitHub issues

## Summary

The gateway code is correct. The issue is Langflow server configuration. You need to:
- Set `LANGFLOW_AUTO_LOGIN=True` and `LANGFLOW_SKIP_AUTH_AUTO_LOGIN=True`
- OR properly configure API key authentication
- Restart Langflow with these settings

