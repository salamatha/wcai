"""
WhatsApp Gateway Service

A FastAPI service that acts as a bridge between WhatsApp Cloud API and Langflow.
Receives WhatsApp webhooks, forwards messages to Langflow, and sends responses back to WhatsApp.
Now includes database-backed configuration and admin UI.
"""

import logging
import os
from typing import Any
from contextlib import asynccontextmanager

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request, status, Header, Depends
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from models import WhatsAppWebhookPayload, WhatsAppMessage
from database import get_db, init_db
from webhook_handler import process_whatsapp_message_from_db, get_verify_token_from_db
from api_routes import router as api_router

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and create default admin user on startup."""
    # Startup
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized")
    
    # Create default admin user if none exists
    from db_models import User
    from auth import get_password_hash
    db = next(get_db())
    try:
        admin_user = db.query(User).filter(User.email == "admin@example.com").first()
        if not admin_user:
            default_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")
            admin_user = User(
                email="admin@example.com",
                password_hash=get_password_hash(default_password),
                role="admin",
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            logger.info(f"Created default admin user: admin@example.com (password: {default_password})")
            logger.warning("⚠️  Please change the default admin password after first login!")
    except Exception as e:
        logger.error(f"Error creating default admin user: {e}")
        db.rollback()
    finally:
        db.close()
    
    yield
    
    # Shutdown (if needed)
    logger.info("Shutting down...")

# Initialize FastAPI app
app = FastAPI(
    title="WhatsApp Gateway",
    description="Gateway service connecting WhatsApp Cloud API with Langflow",
    version="2.0.0",
    lifespan=lifespan,
)

# Add CORS middleware to allow WhatsApp to call the webhook
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)

# Mount static files for frontend (React build output)
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    # Mount static assets (JS, CSS, etc.) - Vite builds to assets/
    assets_dir = os.path.join(static_dir, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")


@app.get("/")
async def root():
    """Serve React app index.html."""
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        from fastapi.responses import FileResponse
        return FileResponse(index_path)
    return {
        "status": "ok",
        "service": "whatsapp-gateway",
        "version": "2.0.0",
        "message": "Frontend not built. Run 'npm run build' in frontend directory.",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/webhook/whatsapp/debug")
async def debug_webhook(request: Request):
    """
    Debug endpoint to check webhook configuration.
    Useful for troubleshooting webhook setup issues.
    """
    verify_token = os.getenv("WA_VERIFY_TOKEN", "")
    
    debug_info = {
        "status": "ok",
        "verify_token_configured": bool(verify_token),
        "verify_token_preview": verify_token[:10] + "..." if verify_token else "NOT SET",
        "request_url": str(request.url),
        "request_method": request.method,
        "query_params": dict(request.query_params),
        "headers": dict(request.headers),
        "endpoints": {
            "verify": "/webhook/whatsapp/verify",
            "webhook": "/webhook/whatsapp",
        },
        "instructions": {
            "1": "Set WA_VERIFY_TOKEN in .env file",
            "2": "Configure webhook in WhatsApp with: https://your-domain.com/webhook/whatsapp",
            "3": "Use the same verify token in WhatsApp webhook settings",
            "4": "WhatsApp will call /webhook/whatsapp/verify with mode=subscribe&token=YOUR_TOKEN&challenge=RANDOM",
        },
    }
    
    return JSONResponse(content=debug_info)


@app.get("/webhook/whatsapp")
async def whatsapp_webhook_get(
    request: Request,
    mode: str = Query(None, description="Should be 'subscribe' for verification"),
    token: str = Query(None, description="Verify token from WhatsApp"),
    challenge: str = Query(None, description="Challenge string to echo back"),
    # WhatsApp uses hub.* prefix for parameters
    hub_mode: str = Query(None, alias="hub.mode", description="WhatsApp hub.mode parameter"),
    hub_verify_token: str = Query(None, alias="hub.verify_token", description="WhatsApp hub.verify_token parameter"),
    hub_challenge: str = Query(None, alias="hub.challenge", description="WhatsApp hub.challenge parameter"),
    db: Session = Depends(get_db),
):
    """
    Handle GET requests to /webhook/whatsapp.
    
    WhatsApp calls this endpoint with GET for verification using either:
    - Standard params: mode, token, challenge
    - WhatsApp params: hub.mode, hub.verify_token, hub.challenge
    """
    # Normalize parameters (WhatsApp uses hub.* prefix)
    actual_mode = hub_mode or mode
    actual_token = hub_verify_token or token
    actual_challenge = hub_challenge or challenge
    
    # Log all parameters for debugging
    logger.info("=" * 60)
    logger.info("WEBHOOK VERIFICATION REQUEST (GET /webhook/whatsapp)")
    logger.info("=" * 60)
    logger.info(f"Request URL: {request.url}")
    logger.info(f"Query Params: {dict(request.query_params)}")
    logger.info(f"Mode: {actual_mode} (from hub.mode={hub_mode} or mode={mode})")
    logger.info(f"Token: {actual_token} (from hub.verify_token={hub_verify_token} or token={token})")
    logger.info(f"Challenge: {actual_challenge} (from hub.challenge={hub_challenge} or challenge={challenge})")
    
    # If this is a verification request (has mode, token, challenge)
    if actual_mode and actual_token and actual_challenge:
        logger.info("Verification request detected")
        verify_token = get_verify_token_from_db(db=db)
        
        logger.info(
            f"Verification: mode={actual_mode}, "
            f"token_matches={actual_token == verify_token}, "
            f"challenge={actual_challenge}"
        )
        logger.info(f"Expected token: {verify_token[:20]}..." if verify_token else "NOT SET")
        
        if actual_mode == "subscribe" and actual_token == verify_token:
            logger.info(f"✅ VERIFICATION SUCCESSFUL! Returning challenge: {actual_challenge}")
            return PlainTextResponse(content=str(actual_challenge))
        else:
            error_msg = f"Verification failed: mode={actual_mode}, token_match={actual_token == verify_token}"
            logger.warning(error_msg)
            raise HTTPException(status_code=403, detail=error_msg)
    
    # If not a verification request, return method info
    logger.warning("GET request to /webhook/whatsapp without verification parameters")
    return JSONResponse(
        status_code=405,
        content={
            "error": "Method Not Allowed",
            "message": "This endpoint accepts POST requests for webhooks. For verification, use GET with hub.mode, hub.verify_token, and hub.challenge parameters",
            "accepted_methods": ["POST"],
            "verification_endpoint": "/webhook/whatsapp/verify"
        }
    )


@app.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Receive webhook from WhatsApp Cloud API.
    
    Processes incoming WhatsApp messages and forwards them to Langflow.
    Sends the Langflow response back to WhatsApp.
    Now uses database configuration instead of environment variables.
    """
    try:
        # Parse the webhook payload
        payload = await request.json()
        logger.info(f"Received WhatsApp webhook: {payload}")

        # Validate and extract message from WhatsApp payload
        webhook_data = WhatsAppWebhookPayload(**payload)
        
        # Extract the message entry
        if not webhook_data.entry:
            logger.warning("No entry found in webhook payload")
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"status": "ok", "message": "No entry in payload"},
            )

        # Process each entry
        for entry in webhook_data.entry:
            if not entry.changes:
                continue

            for change in entry.changes:
                if change.field != "messages":
                    continue

                if not change.value or not change.value.messages:
                    # This might be a status update or other non-message event
                    logger.info("Received non-message event, skipping")
                    continue

                # Process each message using database configuration
                for message in change.value.messages:
                    await process_whatsapp_message_from_db(
                        message, 
                        change.value.metadata,
                        db
                    )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ok"},
        )

    except Exception as e:
        logger.error(f"Error processing WhatsApp webhook: {e}", exc_info=True)
        # Return 200 to WhatsApp to prevent retries for malformed requests
        # but log the error for debugging
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "error", "message": str(e)},
        )




@app.get("/webhook/whatsapp/verify")
async def verify_webhook(
    request: Request,
    mode: str = Query(None, description="Should be 'subscribe'"),
    token: str = Query(None, description="Verify token from WhatsApp"),
    challenge: str = Query(None, description="Challenge string to echo back"),
    ngrok_skip_browser_warning: str = Header(None, alias="ngrok-skip-browser-warning"),
    db: Session = Depends(get_db),
):
    """
    Webhook verification endpoint for WhatsApp Cloud API.
    
    WhatsApp will call this endpoint during webhook setup to verify ownership.
    This endpoint must be GET (not POST) as per WhatsApp Cloud API requirements.
    
    Now uses database configuration, with fallback to environment variables.
    """
    # Try to get verify token from database, fallback to env
    verify_token = get_verify_token_from_db(db=db)
    
    # Log full request details for debugging
    logger.info("=" * 60)
    logger.info("WEBHOOK VERIFICATION REQUEST RECEIVED")
    logger.info("=" * 60)
    logger.info(f"Request URL: {request.url}")
    logger.info(f"Request Method: {request.method}")
    logger.info(f"Query Params: {dict(request.query_params)}")
    logger.info(f"Mode: {mode}")
    logger.info(f"Token provided: {'yes' if token else 'no'}")
    logger.info(f"Token value: {token}")
    logger.info(f"Expected token: {verify_token[:20]}..." if verify_token else "NOT SET")
    logger.info(f"Token matches: {token == verify_token}")
    logger.info(f"Challenge: {challenge}")
    logger.info("=" * 60)
    
    # Check if verify token is set
    if not verify_token:
        logger.error("Verify token is not set in database or environment variables!")
        raise HTTPException(
            status_code=500,
            detail="Server configuration error: Verify token not set"
        )
    
    # Validate the verification request
    if mode == "subscribe" and token == verify_token:
        logger.info(f"✅ VERIFICATION SUCCESSFUL! Returning challenge: {challenge}")
        # WhatsApp requires the challenge to be returned as plain text (not JSON)
        if challenge:
            return PlainTextResponse(content=str(challenge))
        else:
            logger.warning("Challenge is missing, returning default")
            return PlainTextResponse(content="200")
    else:
        # Detailed error logging
        if mode != "subscribe":
            error_detail = f"Invalid mode: {mode} (expected 'subscribe')"
        elif token != verify_token:
            error_detail = "Token mismatch"
            logger.warning(f"Token mismatch - Expected: {verify_token}, Got: {token}")
        else:
            error_detail = "Verification failed"
        
        logger.error(f"❌ VERIFICATION FAILED: {error_detail}")
        raise HTTPException(status_code=403, detail=error_detail)


# Catch-all route for React Router (must be last, after all other routes)
@app.get("/{full_path:path}")
async def serve_react_app(full_path: str):
    """Serve React app for client-side routing."""
    # Don't interfere with API or webhook routes
    if full_path.startswith("api/") or full_path.startswith("webhook/") or full_path.startswith("assets/"):
        raise HTTPException(status_code=404)
    
    # Serve index.html for all other routes (React Router will handle routing)
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        from fastapi.responses import FileResponse
        return FileResponse(index_path)
    raise HTTPException(status_code=404, detail="Frontend not built. Run 'npm run build' in frontend directory.")


if __name__ == "__main__":
    # Note: Environment variables are now optional (config stored in database)
    # Only basic app config needs env vars
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting WhatsApp Gateway on port {port}")
    logger.info("Access the admin UI at: http://localhost:{port}/")
    logger.info("Default admin credentials: admin@example.com / admin123")
    uvicorn.run(app, host="0.0.0.0", port=port)

