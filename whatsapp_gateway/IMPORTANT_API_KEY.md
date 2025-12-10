# ⚠️ IMPORTANT: API Key Confusion

## You're Using the Wrong API Key!

I noticed you're trying to use a **WhatsApp access token** as the Langflow API key. These are **different**:

- **WhatsApp Access Token** (`WA_ACCESS_TOKEN`): Used to send messages via WhatsApp Cloud API
- **Langflow API Key** (`LANGFLOW_API_KEY`): Used to authenticate with Langflow API

## How to Get Langflow API Key

### Step 1: Open Langflow UI
1. Go to: http://localhost:7860
2. Log in if required

### Step 2: Create API Key
1. Click on your **profile icon** (top right corner)
2. Go to **Settings** → **API Keys** (or similar)
3. Click **Create API Key** or **Generate API Key**
4. **Copy the API key** - it will look like: `sk-...` or `lf-...`

### Step 3: Update .env File
Open `whatsapp_gateway/.env` and update:

```env
# Langflow Configuration
LANGFLOW_BASE_URL=http://localhost:7860
LANGFLOW_API_KEY=sk-YOUR_ACTUAL_LANGFLOW_API_KEY_HERE  # ← This should be from Langflow, not WhatsApp!
LANGFLOW_FLOW_ID=a59431ef-abda-4869-b4be-a5bac294fee9

# WhatsApp Cloud API Configuration  
WA_ACCESS_TOKEN=EAAQ6WExfm3cB...  # ← This is for WhatsApp (keep this separate)
WA_PHONE_NUMBER_ID=930133506839614
WA_VERIFY_TOKEN=ESQUARE_VERIFY_2025
```

## Quick Test

After updating the API key, test using the PowerShell script:

```powershell
.\test_langflow_quick.ps1
```

Or use Python test script:
```powershell
python test_langflow_api.py
```

## If You Can't Find API Keys in Langflow UI

1. **Check Langflow version** - Some versions have API keys in different locations
2. **Check if auto-login is enabled** - You might not need an API key
3. **Check Langflow documentation**: https://docs.langflow.org/api-keys-and-authentication

## Summary

- ✅ **WA_ACCESS_TOKEN**: For WhatsApp (you have this)
- ❌ **LANGFLOW_API_KEY**: For Langflow (you need to create this in Langflow UI)

Don't mix them up!

