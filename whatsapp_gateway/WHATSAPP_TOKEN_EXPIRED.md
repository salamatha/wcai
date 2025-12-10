# WhatsApp Access Token Expired - How to Fix

## The Problem
Your WhatsApp Cloud API access token has expired. The error shows:
```
Session has expired on Wednesday, 10-Dec-25 05:00:00 PST
```

## Solution: Get a New Access Token

### Step 1: Go to Meta for Developers
1. Go to: https://developers.facebook.com/
2. Log in with your Facebook account
3. Navigate to your WhatsApp app

### Step 2: Get New Access Token
1. Go to **Tools** → **Graph API Explorer** (or **Configuration** → **Access Tokens**)
2. Select your WhatsApp app from the dropdown
3. Select permissions: `whatsapp_business_messaging`, `whatsapp_business_management`
4. Click **Generate Access Token**
5. **Copy the new token** (it will look like: `EAAQ6WExfm3cB...`)

### Step 3: Update Your .env File
1. Open `whatsapp_gateway/.env`
2. Update `WA_ACCESS_TOKEN` with the new token:
   ```env
   WA_ACCESS_TOKEN=your_new_access_token_here
   ```
3. Save the file

### Step 4: Restart Gateway
```powershell
# Stop gateway (Ctrl+C)
python main.py
```

## Important Notes

### Token Expiration
- **Short-lived tokens**: Expire in 1-2 hours (for testing)
- **Long-lived tokens**: Expire in 60 days
- **System User tokens**: Don't expire (for production)

### For Production
For production, you should:
1. Use a **System User** token (doesn't expire)
2. Or implement **token refresh** logic
3. Or use **WhatsApp Business API** with proper authentication

### Getting Long-Lived Token
1. Use Graph API Explorer to generate short-lived token
2. Exchange it for long-lived token:
   ```
   GET https://graph.facebook.com/v21.0/oauth/access_token?
     grant_type=fb_exchange_token&
     client_id={app-id}&
     client_secret={app-secret}&
     fb_exchange_token={short-lived-token}
   ```

## Quick Fix
1. Get new token from Meta for Developers
2. Update `.env` file
3. Restart gateway
4. Test again

The gateway will work immediately after updating the token!

