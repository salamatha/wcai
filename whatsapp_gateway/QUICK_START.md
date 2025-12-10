# Quick Start Guide

## Step 1: Build the Frontend (One Time)

```bash
cd whatsapp_gateway/frontend
npm install
npm run build
```

This creates the static files in `../static` directory.

## Step 2: Start the Backend Server

```bash
cd whatsapp_gateway
python main.py
```

## Step 3: Access the App

Open your browser: **http://localhost:8000**

Login with:
- Email: `admin@example.com`
- Password: `admin123`

---

## Development Mode (If you want hot-reload)

### Terminal 1: Backend
```bash
cd whatsapp_gateway
python main.py
```

### Terminal 2: Frontend Dev Server
```bash
cd whatsapp_gateway/frontend
npm run dev
```

Then access: **http://localhost:5173**

---

## Troubleshooting

1. **If login doesn't work:**
   - Make sure backend is running: Check `http://localhost:8000/health`
   - Open browser console (F12) and check for errors
   - Verify admin user exists: Run `python init_db.py` if needed

2. **If frontend shows "Frontend not built":**
   - Run `npm run build` in the `frontend` directory

3. **If API calls fail:**
   - Check backend logs for errors
   - Verify CORS is enabled (it should be by default)

