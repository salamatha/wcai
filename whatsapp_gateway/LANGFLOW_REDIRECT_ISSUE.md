# Langflow Redirecting API Requests to Frontend

## Problem
Langflow is returning HTML (frontend page) for ALL API requests, even with valid API keys. This means Langflow is redirecting API requests to the frontend.

## Root Cause
Langflow server is likely configured to redirect unauthenticated or improperly authenticated requests to the frontend page instead of returning JSON errors.

## Solutions

### Solution 1: Check Langflow Server Configuration

Langflow might need environment variables to allow API access:

1. **Check if Langflow is running with proper API access:**
   - Look at how you started Langflow
   - Check if there are any environment variables set

2. **Try setting these environment variables when starting Langflow:**
   ```bash
   LANGFLOW_AUTO_LOGIN=True
   LANGFLOW_SKIP_AUTH_AUTO_LOGIN=True
   ```

### Solution 2: Use Langflow's Internal API Port

Some Langflow setups have a separate API port. Check if Langflow is running on a different port for API access.

### Solution 3: Check Langflow Version

Older versions of Langflow might handle API authentication differently. Check your Langflow version:
```bash
langflow --version
```

### Solution 4: Access Langflow API via Different Method

Try accessing the API with a session cookie instead of API key:

1. Open Langflow UI in browser: http://localhost:7860
2. Log in
3. Open browser DevTools (F12)
4. Go to Application/Storage → Cookies
5. Copy the `access_token_lf` cookie value
6. Use that as a Bearer token instead of API key

### Solution 5: Check Langflow Logs

Check Langflow server logs when you make an API request. They might show why it's redirecting.

## Quick Test

Try accessing the health endpoint:
```powershell
Invoke-RestMethod -Uri "http://localhost:7860/health" -Method Get
```

If this also returns HTML, then Langflow is definitely redirecting all requests.

## Next Steps

1. **Check how Langflow was started** - Look for startup command or configuration
2. **Check Langflow documentation** for API access requirements
3. **Try accessing API from Langflow UI** - Use the "API Access" pane in a flow to see the correct curl command
4. **Check if there's a separate API endpoint** or port

## Alternative: Use Langflow's Webhook Component

Instead of calling the API directly, you could:
1. Set up a webhook component in your Langflow flow
2. Have the gateway call the webhook endpoint instead
3. This might bypass the redirect issue

