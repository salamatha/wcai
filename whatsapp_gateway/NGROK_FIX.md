# Fix for ngrok Free Tier Warning Page Issue

## Problem

ngrok free tier shows an interstitial warning page that blocks automated requests from WhatsApp. WhatsApp's verification request can't click through this page, causing verification to fail.

## Solution 1: Use ngrok with Skip Browser Warning (Recommended)

When starting ngrok, add the header bypass:

```bash
ngrok http 8000 --request-header-add "ngrok-skip-browser-warning: true"
```

Or set it as an environment variable:
```bash
export NGROK_SKIP_BROWSER_WARNING=true
ngrok http 8000
```

## Solution 2: Use ngrok Static Domain (If Available)

If you have ngrok account with static domains:
```bash
ngrok http 8000 --domain=your-static-domain.ngrok-free.app
```

## Solution 3: Upgrade ngrok or Use Alternative

### Option A: ngrok Paid Plan
- Removes the warning page
- Provides static domains
- Better for production

### Option B: Use Alternative Tunneling Services
- **Cloudflare Tunnel** (free, no warning pages)
- **localtunnel** (free, but less reliable)
- **serveo** (free SSH-based)

### Option C: Deploy to a Real Server
- Use a VPS (DigitalOcean, AWS, etc.)
- Use a proper domain with HTTPS
- No tunneling needed

## Solution 4: Cloudflare Tunnel (Free, No Warning Pages)

1. Install cloudflared:
   ```bash
   # Windows (using Chocolatey)
   choco install cloudflared
   
   # Or download from: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/
   ```

2. Run tunnel:
   ```bash
   cloudflared tunnel --url http://localhost:8000
   ```

3. Use the provided URL (no warning pages!)

## Quick Test

After applying any solution, test:

```bash
curl "https://your-url/webhook/whatsapp/verify?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=12345"
```

Should return: `12345` (not HTML)

## Current Status

Your gateway code now handles the ngrok header if present, but WhatsApp still needs to reach the endpoint without the warning page.

**Immediate fix:** Restart ngrok with the skip warning header:
```bash
ngrok http 8000 --request-header-add "ngrok-skip-browser-warning: true"
```

Then update your webhook URL in WhatsApp to the new ngrok URL.

