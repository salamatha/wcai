# Troubleshooting: "Callback URL or verify token couldn't be validated"

## Quick Diagnostic Steps

### Step 1: Check if your gateway is running and accessible

```bash
# Test locally
curl http://localhost:8000/health

# Should return: {"status":"healthy"}
```

### Step 2: Check your verify token is set

```bash
# In your gateway directory, check .env file
cat .env | grep WA_VERIFY_TOKEN

# Should show: WA_VERIFY_TOKEN=ESQUARE_VERIFY_2025
```

### Step 3: Test the verification endpoint manually

**If using ngrok:**
```bash
# Replace with your actual ngrok URL
curl "https://your-ngrok-url.ngrok-free.app/webhook/whatsapp/verify?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=12345"
```

**Expected response:** `12345` (the challenge value as plain text)

**If this fails, the issue is with your endpoint setup.**

### Step 4: Check gateway logs

When you click "Verify and Save" in WhatsApp, watch your gateway logs. You should see:

```
INFO - ============================================================
INFO - WEBHOOK VERIFICATION REQUEST RECEIVED
INFO - ============================================================
INFO - Request URL: https://...
INFO - Mode: subscribe
INFO - Token provided: yes
INFO - Token matches: yes/no
...
```

**If you DON'T see these logs, WhatsApp cannot reach your endpoint.**

## Common Issues and Solutions

### Issue 1: Gateway not publicly accessible

**Symptoms:**
- No logs appear when clicking "Verify and Save"
- Manual curl test fails from outside your network

**Solution:**
1. Make sure ngrok is running:
   ```bash
   ngrok http 8000
   ```
2. Copy the HTTPS URL (not HTTP)
3. Make sure the URL is accessible:
   ```bash
   curl https://your-ngrok-url.ngrok-free.app/health
   ```

### Issue 2: Verify token mismatch

**Symptoms:**
- Logs show "Token matches: no"
- Error in logs: "Token mismatch"

**Solution:**
1. Check your `.env` file:
   ```env
   WA_VERIFY_TOKEN=ESQUARE_VERIFY_2025
   ```
2. **Restart your gateway** after changing `.env`:
   ```bash
   # Stop the gateway (Ctrl+C)
   # Start it again
   python main.py
   ```
3. In WhatsApp webhook config, enter **exactly** the same token:
   - No extra spaces
   - No quotes
   - Case-sensitive
   - Copy-paste to avoid typos

### Issue 3: Wrong callback URL format

**Symptoms:**
- Verification fails immediately
- No request reaches your gateway

**Solution:**
- Use HTTPS (not HTTP): `https://your-url.com/webhook/whatsapp`
- No trailing slash: `/webhook/whatsapp` (not `/webhook/whatsapp/`)
- Use the exact path: `/webhook/whatsapp` (WhatsApp will automatically call `/webhook/whatsapp/verify`)

### Issue 4: ngrok URL changed

**Symptoms:**
- Worked before, now fails
- ngrok shows different URL

**Solution:**
1. Get new ngrok URL
2. Update webhook callback URL in WhatsApp
3. Try verification again

### Issue 5: Gateway not running

**Symptoms:**
- Connection timeout errors
- No response from endpoint

**Solution:**
```bash
cd whatsapp_gateway
python main.py
```

Make sure you see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step-by-Step Verification

### 1. Verify Environment Setup

```bash
cd whatsapp_gateway
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('WA_VERIFY_TOKEN:', os.getenv('WA_VERIFY_TOKEN', 'NOT SET'))"
```

Should output: `WA_VERIFY_TOKEN: ESQUARE_VERIFY_2025`

### 2. Start Gateway

```bash
python main.py
```

Keep this terminal open and watch for logs.

### 3. Start ngrok (in another terminal)

```bash
ngrok http 8000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok-free.app`)

### 4. Test Endpoint

```bash
# Replace with your ngrok URL and verify token
curl "https://abc123.ngrok-free.app/webhook/whatsapp/verify?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=test123"
```

Should return: `test123`

### 5. Configure in WhatsApp

1. Go to Meta for Developers → Your App → Configuration → Webhooks
2. Click "Edit" or "Add webhook"
3. **Callback URL**: `https://abc123.ngrok-free.app/webhook/whatsapp`
4. **Verify token**: `ESQUARE_VERIFY_2025` (exact match, no spaces)
5. Click "Verify and Save"

### 6. Watch Gateway Logs

You should immediately see verification logs. If successful:
```
INFO - ✅ VERIFICATION SUCCESSFUL! Returning challenge: ...
```

## Debug Endpoint

Access the debug endpoint to see configuration:

```bash
curl https://your-ngrok-url.ngrok-free.app/webhook/whatsapp/debug
```

This shows:
- If verify token is configured
- Request details
- Endpoint information

## Still Not Working?

### Run the test script

```bash
python test_webhook.py
```

This will test:
- Debug endpoint accessibility
- Verification endpoint with correct token
- Verification endpoint with wrong token
- Missing parameters

### Check These One More Time

1. ✅ Gateway is running (`python main.py`)
2. ✅ ngrok is running and showing HTTPS URL
3. ✅ `WA_VERIFY_TOKEN` is set in `.env` file
4. ✅ Gateway was restarted after setting `WA_VERIFY_TOKEN`
5. ✅ Callback URL uses HTTPS
6. ✅ Callback URL is `/webhook/whatsapp` (not `/verify`)
7. ✅ Verify token in WhatsApp matches `.env` exactly
8. ✅ Manual curl test returns the challenge value

### Get Help

If still not working, check your gateway logs when clicking "Verify and Save" in WhatsApp. The logs will show exactly what WhatsApp sent and why verification failed.

Share these details:
- Gateway logs (when clicking verify)
- Result of manual curl test
- Debug endpoint output
- Your `.env` file (with tokens redacted)

