# How to Start the Server

## Option 1: Development Mode (Recommended for Development)

### Step 1: Start the Backend
```bash
cd whatsapp_gateway
python main.py
```
The backend will run on `http://localhost:8000`

### Step 2: Start the Frontend Dev Server (in a separate terminal)
```bash
cd whatsapp_gateway/frontend
npm install  # First time only
npm run dev
```
The frontend dev server will run on `http://localhost:5173` and proxy API calls to the backend.

**Access the app at: http://localhost:5173**

---

## Option 2: Production Mode (Single Server)

### Step 1: Build the Frontend
```bash
cd whatsapp_gateway/frontend
npm install  # First time only
npm run build
```
This builds the React app and outputs to `../static` directory.

### Step 2: Start the Backend
```bash
cd whatsapp_gateway
python main.py
```
The backend serves both the API and the built frontend.

**Access the app at: http://localhost:8000**

---

## Quick Start (Production Mode)

If you just want to run everything from one server:

```bash
# Terminal 1: Build frontend (one time, or after making changes)
cd whatsapp_gateway/frontend
npm install
npm run build

# Terminal 2: Start backend
cd whatsapp_gateway
python main.py
```

Then open: **http://localhost:8000**

---

## Troubleshooting Login Issues

1. **Make sure backend is running**: Check `http://localhost:8000/health` - should return `{"status": "healthy"}`

2. **Check API endpoint**: Try `http://localhost:8000/api/auth/login` in browser (should show method not allowed, which is correct for GET)

3. **Check browser console**: Open DevTools (F12) → Console tab, look for errors

4. **Check Network tab**: In DevTools → Network, see if the login request is being made and what the response is

5. **Default credentials**: 
   - Email: `admin@example.com`
   - Password: `admin123`

6. **If admin user doesn't exist**: Run `python init_db.py` to create it

