# Frontend Setup Instructions

## Quick Start

1. **Install Node.js** (if not already installed)
   - Download from https://nodejs.org/
   - Version 18+ recommended

2. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

3. **Development mode:**
   ```bash
   npm run dev
   ```
   - Frontend runs on http://localhost:5173
   - Backend should be running on http://localhost:8000
   - Vite proxy will forward `/api` requests to backend

4. **Build for production:**
   ```bash
   npm run build
   ```
   - Builds React app to `../static` directory
   - Backend will serve these static files

## Accessing the Admin UI

After building:
- Start the backend: `python main.py`
- Access: http://localhost:8000
- Login with: `admin@example.com` / `admin123`

## Development Workflow

1. Start backend: `python main.py` (in `whatsapp_gateway` directory)
2. Start frontend dev server: `npm run dev` (in `frontend` directory)
3. Make changes to React components
4. Changes hot-reload automatically
5. When ready, build: `npm run build`

## Project Structure

```
frontend/
├── src/
│   ├── pages/          # Page components (Login, Channels, Flows, Mappings)
│   ├── components/     # Reusable components (Layout)
│   ├── contexts/       # React contexts (AuthContext)
│   ├── utils/          # Utilities (API client)
│   ├── App.jsx         # Main app component with routing
│   ├── main.jsx        # Entry point
│   └── index.css       # Global styles
├── package.json        # Dependencies
├── vite.config.js      # Vite configuration
└── index.html          # HTML template
```

## Features

- ✅ Login page with JWT authentication
- ✅ Protected routes (redirects to login if not authenticated)
- ✅ Channels page (CRUD for WhatsApp channels)
- ✅ Flows page (CRUD for Langflow flows)
- ✅ Mappings page (CRUD for channel-flow mappings)
- ✅ Clean, simple UI
- ✅ No external CSS frameworks (vanilla CSS)

