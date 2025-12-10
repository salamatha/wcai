# FIX NGROK WARNING PAGE - STEP BY STEP

## The Problem
You're getting HTML (ngrok warning page) instead of your gateway response. This blocks WhatsApp verification.

## Solution: Restart ngrok with Skip Warning

### Step 1: Stop Current ngrok
Press `Ctrl+C` in the terminal where ngrok is running.

### Step 2: Restart ngrok with Skip Warning Header

**Windows PowerShell:**
```powershell
ngrok http 8000 --request-header-add "ngrok-skip-browser-warning: true"
```

**Windows CMD:**
```cmd
ngrok http 8000 --request-header-add "ngrok-skip-browser-warning: true"
```

### Step 3: Get Your NEW ngrok URL
You'll see output like:
```
Forwarding   https://abc123-new-url.ngrok-free.app -> http://localhost:8000
```

**Copy the HTTPS URL** (the one starting with `https://`)

### Step 4: Test the New URL
```powershell
curl "https://your-NEW-ngrok-url.ngrok-free.app/webhook/whatsapp?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=12345"
```

**Should return:** `12345` (not HTML!)

### Step 5: Update WhatsApp Webhook
1. Go to Meta for Developers → Your App → Configuration → Webhooks
2. Edit webhook
3. **Callback URL:** `https://your-NEW-ngrok-url.ngrok-free.app/webhook/whatsapp`
4. **Verify token:** `ESQUARE_VERIFY_2025`
5. Click "Verify and Save"

## Alternative: Use Cloudflare Tunnel (No Warning Pages)

If ngrok still doesn't work:

1. **Download cloudflared:**
   - Go to: https://github.com/cloudflare/cloudflared/releases/latest
   - Download `cloudflared-windows-amd64.exe`
   - Rename to `cloudflared.exe` and put in a folder in your PATH

2. **Run tunnel:**
   ```powershell
   cloudflared tunnel --url http://localhost:8000
   ```

3. **Use the URL it provides** (no warning pages!)

## Verify It's Working

After restarting ngrok with skip warning, test:

```powershell
curl "https://your-new-url/webhook/whatsapp?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=test123"
```

**Expected:** `test123` (plain text, not HTML)

**If you still get HTML:** The skip warning header didn't work. Use Cloudflare Tunnel instead.

