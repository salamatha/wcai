# QUICK FIX: ngrok Warning Page Issue

## The Problem

Your ngrok URL (`https://marlen-plumiest-velva.ngrok-free.dev`) is showing an HTML warning page instead of your gateway. WhatsApp's automated verification can't click through this page.

## Immediate Solution: Restart ngrok with Skip Warning

**Stop your current ngrok** (Ctrl+C), then restart it with:

```bash
ngrok http 8000 --request-header-add "ngrok-skip-browser-warning: true"
```

This will give you a NEW URL. Use that new URL in WhatsApp webhook configuration.

## Alternative: Use Cloudflare Tunnel (Free, No Warning Pages)

1. **Install cloudflared:**
   - Download from: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/
   - Or use: `choco install cloudflared` (Windows)

2. **Run tunnel:**
   ```bash
   cloudflared tunnel --url http://localhost:8000
   ```

3. **Use the provided URL** (no warning pages!)

## Test After Fix

```bash
curl "https://your-new-url/webhook/whatsapp/verify?mode=subscribe&token=ESQUARE_VERIFY_2025&challenge=12345"
```

Should return: `12345` (not HTML)

## Then Configure in WhatsApp

1. Use the NEW URL from ngrok/cloudflared
2. Callback URL: `https://your-new-url/webhook/whatsapp`
3. Verify token: `ESQUARE_VERIFY_2025`
4. Click "Verify and Save"

