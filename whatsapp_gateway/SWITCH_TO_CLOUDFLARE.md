# Switch to Cloudflare Tunnel (No Warning Pages!)

## Why Cloudflare Tunnel?
- ✅ Free
- ✅ No warning pages
- ✅ More reliable for webhooks
- ✅ Works perfectly with WhatsApp

## Step-by-Step Setup

### Step 1: Download cloudflared

**Option A: Using Chocolatey (if installed)**
```powershell
choco install cloudflared
```

**Option B: Manual Download**
1. Go to: https://github.com/cloudflare/cloudflared/releases/latest
2. Download: `cloudflared-windows-amd64.exe`
3. Rename to: `cloudflared.exe`
4. Put it in a folder (e.g., `C:\cloudflared\`)
5. Add that folder to your PATH, OR run from that folder

### Step 2: Start Your Gateway
Make sure your gateway is running:
```powershell
cd C:\Users\Lenovo\Projects\WCAI\whatsapp_gateway
python main.py
```

Keep this running in one terminal.

### Step 3: Start Cloudflare Tunnel
In a **NEW terminal/PowerShell window**:

```powershell
# If cloudflared is in PATH:
cloudflared tunnel --url http://localhost:8000

# OR if you downloaded it manually:
cd C:\path\to\cloudflared
.\cloudflared.exe tunnel --url http://localhost:8000
```

You'll see output like:
```
+--------------------------------------------------------------------------------------------+
|  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable): |
|  https://random-words-1234.trycloudflare.com                                             |
+--------------------------------------------------------------------------------------------+
```

### Step 4: Copy the URL
Copy the `https://random-words-1234.trycloudflare.com` URL.

### Step 5: Test It
```powershell
curl "https://your-cloudflare-url.trycloudflare.com/webhook/whatsapp?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=12345"
```

**Should return:** `12345` (not HTML!)

### Step 6: Configure WhatsApp Webhook
1. Go to Meta for Developers → Your App → Configuration → Webhooks
2. Edit webhook
3. **Callback URL:** `https://your-cloudflare-url.trycloudflare.com/webhook/whatsapp`
4. **Verify token:** `ESQUARE_VERIFY_2025`
5. Click "Verify and Save"

## Important Notes

- **Keep both terminals running:**
  - Terminal 1: Your gateway (`python main.py`)
  - Terminal 2: Cloudflare tunnel (`cloudflared tunnel --url http://localhost:8000`)

- **Cloudflare URLs change each time you restart** (unless you set up a named tunnel)
- For production, consider setting up a named tunnel with a persistent domain

## Troubleshooting

### "cloudflared not found"
- Make sure you downloaded it and it's in your PATH
- Or run it from the folder where you downloaded it

### "Connection refused"
- Make sure your gateway is running on port 8000
- Check: `curl http://localhost:8000/health`

### Still getting HTML
- Make sure you're using the Cloudflare URL, not ngrok
- Check that cloudflared is actually running

