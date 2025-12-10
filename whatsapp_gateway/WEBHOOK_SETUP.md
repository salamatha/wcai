# WhatsApp Webhook Setup & Troubleshooting Guide

## Common Error: "The callback URL or verify token couldn't be validated"

This error occurs when WhatsApp cannot verify your webhook endpoint. Follow these steps to fix it.

## Step-by-Step Setup

### 1. Set Your Verify Token

In your `.env` file, make sure `WA_VERIFY_TOKEN` is set:
```env
WA_VERIFY_TOKEN=ESQUARE_VERIFY_2025
```

**Important:** Use a strong, random token. The token you set here must **exactly match** the token you enter in WhatsApp's webhook configuration.

### 2. Start Your Gateway

```bash
cd whatsapp_gateway
python main.py
```

The gateway should start on `http://localhost:8000` (or your configured PORT).

### 3. Make Your Gateway Publicly Accessible

WhatsApp needs to reach your webhook endpoint. For local development, use **ngrok**:

```bash
# Install ngrok if you haven't: https://ngrok.com/download
ngrok http 8000
```

This will give you a public URL like:
```
https://abc123.ngrok-free.app
```

**Important:** Copy the HTTPS URL (not HTTP). WhatsApp requires HTTPS.

### 4. Test Your Verification Endpoint

Before configuring in WhatsApp, test that your endpoint works:

```bash
# In another terminal
python test_webhook.py
```

Or manually test with curl:
```bash
curl "https://your-ngrok-url.ngrok-free.app/webhook/whatsapp/verify?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=12345"
```

**Expected response:** The challenge value (e.g., `12345`) as plain text.

### 5. Configure Webhook in WhatsApp

1. Go to [Meta for Developers](https://developers.facebook.com/)
2. Navigate to your WhatsApp app
3. Go to **Configuration** → **Webhooks**
4. Click **Edit** or **Add webhook**
5. Enter:
   - **Callback URL**: `https://your-ngrok-url.ngrok-free.app/webhook/whatsapp`
   - **Verify token**: `ESQUARE_VERIFY_2025` (must match your `.env` file exactly)
6. Click **Verify and Save**

### 6. Subscribe to Messages

After verification succeeds:
1. Click **Manage** next to your webhook
2. Subscribe to the `messages` field
3. Save

## Troubleshooting

### Issue: "Callback URL or verify token couldn't be validated"

**Checklist:**

1. ✅ **Is your gateway running?**
   ```bash
   # Check if the service is running
   curl http://localhost:8000/health
   ```
   Should return: `{"status":"healthy"}`

2. ✅ **Is your gateway publicly accessible?**
   - Make sure ngrok is running
   - Test the public URL in your browser: `https://your-ngrok-url.ngrok-free.app/health`
   - Should return: `{"status":"healthy"}`

3. ✅ **Does the verify token match exactly?**
   - Check your `.env` file: `WA_VERIFY_TOKEN=ESQUARE_VERIFY_2025`
   - Check WhatsApp webhook config: Verify token must be exactly `ESQUARE_VERIFY_2025`
   - **No extra spaces, no quotes, case-sensitive**

4. ✅ **Is the endpoint URL correct?**
   - Should be: `https://your-ngrok-url.ngrok-free.app/webhook/whatsapp`
   - **Note:** The verify endpoint is `/webhook/whatsapp/verify` but WhatsApp will call it automatically
   - The callback URL should be `/webhook/whatsapp` (without `/verify`)

5. ✅ **Check gateway logs**
   - When you click "Verify and Save" in WhatsApp, you should see logs in your gateway:
   ```
   INFO - Webhook verification attempt: mode=subscribe, token_provided=yes, ...
   INFO - Webhook verified successfully! Returning challenge: ...
   ```

6. ✅ **Test the endpoint manually**
   ```bash
   # Replace with your actual values
   curl "https://your-ngrok-url.ngrok-free.app/webhook/whatsapp/verify?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=test123"
   ```
   Should return: `test123` (the challenge value)

### Issue: Gateway not receiving webhooks

1. **Check ngrok is still running** - ngrok free tier URLs change on restart
2. **Update webhook URL** in WhatsApp if ngrok URL changed
3. **Check gateway logs** for incoming requests
4. **Verify you subscribed to `messages` field** in webhook settings

### Issue: 403 Forbidden

- Verify token doesn't match
- Check both `.env` file and WhatsApp webhook config
- Make sure there are no extra spaces or characters

### Issue: Connection timeout

- Gateway might not be running
- ngrok might not be running
- Firewall might be blocking connections
- Check if the URL is accessible from outside

## Verification Endpoint Details

The verification endpoint (`GET /webhook/whatsapp/verify`) must:

1. Accept GET requests (not POST)
2. Accept query parameters: `mode`, `token`, `challenge`
3. If `mode="subscribe"` and `token` matches `WA_VERIFY_TOKEN`:
   - Return the `challenge` value as **plain text** (not JSON)
4. Otherwise, return 403 Forbidden

## Testing Checklist

Before configuring in WhatsApp:

- [ ] Gateway is running (`python main.py`)
- [ ] Gateway is accessible locally (`curl http://localhost:8000/health`)
- [ ] ngrok is running and providing HTTPS URL
- [ ] Gateway is accessible via ngrok URL (`curl https://your-url.ngrok-free.app/health`)
- [ ] `WA_VERIFY_TOKEN` is set in `.env` file
- [ ] Verification endpoint returns challenge correctly (test with `test_webhook.py`)
- [ ] You have the exact verify token value ready to paste in WhatsApp

## Still Having Issues?

1. **Check gateway logs** - They show detailed information about verification attempts
2. **Use the test script**: `python test_webhook.py`
3. **Verify ngrok URL** - Make sure it's the HTTPS URL, not HTTP
4. **Check token matching** - Copy-paste the token to avoid typos
5. **Wait a few minutes** - Sometimes WhatsApp takes a moment to verify

## Production Deployment

For production:
- Use a proper domain with HTTPS (WhatsApp requires HTTPS)
- Set up proper SSL certificates
- Use a stable hosting service (not ngrok)
- Keep your `WA_VERIFY_TOKEN` secure and never commit it to version control

