# Fix Langflow Authentication Issue

## Problem
Langflow is returning HTML (frontend page) instead of JSON, indicating authentication failure.

## Solution: Create/Verify API Key in Langflow

### Step 1: Open Langflow UI
1. Go to: http://localhost:7860
2. Log in if required

### Step 2: Create API Key
1. Click on your **profile/account icon** (usually top right)
2. Go to **Settings** or **API Keys**
3. Click **Create API Key** or **Generate API Key**
4. Copy the new API key (it will look like: `sk-...`)

### Step 3: Update .env File
1. Open `whatsapp_gateway/.env`
2. Update `LANGFLOW_API_KEY` with your new API key:
   ```env
   LANGFLOW_API_KEY=sk-your-new-api-key-here
   ```
3. Save the file

### Step 4: Restart Gateway
```powershell
# Stop gateway (Ctrl+C)
python main.py
```

### Step 5: Test Again
```powershell
python test_langflow_api.py
```

Should now return JSON instead of HTML.

## Alternative: Check Langflow Settings

If you can't find API keys in the UI:

1. Check Langflow version - newer versions require API keys
2. Check if `LANGFLOW_AUTO_LOGIN` is enabled
3. Check Langflow logs for authentication errors

## If Still Not Working

1. **Check Langflow is running:**
   ```powershell
   curl http://localhost:7860/health
   ```

2. **Try without API key** (if Langflow allows):
   - Temporarily remove `LANGFLOW_API_KEY` from `.env`
   - Test if it works without authentication

3. **Check Langflow documentation:**
   - See: https://docs.langflow.org/api-keys-and-authentication
   - Verify your Langflow version and authentication requirements

4. **Verify API endpoint:**
   - Make sure you're using the correct endpoint format
   - Check if your Langflow version uses a different API path

## Quick Test Command

After updating API key, test directly:
```powershell
curl -X POST "http://localhost:7860/api/v1/run/a59431ef-abda-4869-b4be-a5bac294fee9" `
  -H "Content-Type: application/json" `
  -H "x-api-key: YOUR_NEW_API_KEY" `
  -d '{\"input_value\": \"Hello\", \"input_type\": \"chat\", \"output_type\": \"chat\"}'
```

Should return JSON, not HTML.

