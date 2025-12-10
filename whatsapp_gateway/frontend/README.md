# WhatsApp Gateway Frontend

React-based admin UI for the WhatsApp Gateway service.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Development mode (with hot reload):
```bash
npm run dev
```

3. Build for production:
```bash
npm run build
```

The build output will be in `../static` directory, which is served by the FastAPI backend.

## Development

The frontend uses Vite for fast development. In development mode, it runs on `http://localhost:5173` with a proxy to the backend API at `http://localhost:8000`.

## Production

After building, the static files are served directly by FastAPI from the `/static` directory. The backend is configured to serve these files.

