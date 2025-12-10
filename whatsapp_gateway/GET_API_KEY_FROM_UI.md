# Get Correct API Call Format from Langflow UI

## The Issue
Langflow API endpoints are redirecting to HTML, but the health endpoint works. This means authentication is the issue.

## Solution: Get API Call Format from Langflow UI

### Step 1: Open Your Flow in Langflow
1. Go to: http://localhost:7860
2. Open your flow (ID: `a59431ef-abda-4869-b4be-a5bac294fee9`)

### Step 2: Get API Code Snippet
1. In the flow, look for an **"API Access"** or **"Code"** button/panel
2. Click on it to see code examples
3. Look for the **curl** or **Python** example
4. **Copy the exact command** - it will show:
   - The correct endpoint URL
   - The correct header format
   - The correct payload format
   - The correct API key format

### Step 3: Test the Exact Command
Use the exact command from Langflow UI to test if it works.

### Step 4: Compare with Our Code
Compare what Langflow UI shows vs what we're sending. Look for differences in:
- Header names (maybe it's `Authorization: Bearer` instead of `x-api-key`)
- API key format
- Endpoint path
- Payload structure

## Alternative: Check Langflow API Documentation

1. Go to: http://localhost:7860/docs (Swagger/OpenAPI docs)
2. Look at the `/api/v1/run/{flow_id}` endpoint
3. See what authentication it requires
4. Test using the "Try it out" feature in the docs

## Quick Check: Is API Key in Query Parameter?

Some Langflow versions expect the API key as a query parameter instead of header:

```powershell
$url = "http://localhost:7860/api/v1/run/a59431ef-abda-4869-b4be-a5bac294fee9?api_key=sk-W45PTf4huleRF9Gpre1bmhtEqoXaiiGlLYzllpkGWsM"
$body = @{input_value='Hello'; input_type='chat'; output_type='chat'} | ConvertTo-Json
Invoke-RestMethod -Uri $url -Method Post -Body $body -ContentType "application/json"
```

Try this and see if it works!

