from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import logging
import os

from backend.config import settings
from backend.api.v1 import audio

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="OpenAI-compatible Whisper API with WhisperX enhancements"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.MODEL_CACHE_DIR, exist_ok=True)

# Mount frontend static files
if os.path.exists("frontend/static"):
    app.mount("/static", StaticFiles(directory="frontend/static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the frontend HTML"""
    if os.path.exists("frontend/index.html"):
        with open("frontend/index.html", "r", encoding="utf-8") as f:
            return f.read()
    else:
        return """
        <html>
            <head><title>WhisperX API</title></head>
            <body>
                <h1>WhisperX API Service</h1>
                <p>API is running. Visit <a href="/docs">/docs</a> for API documentation.</p>
            </body>
        </html>
        """


# Include API routers
app.include_router(
    audio.router,
    prefix=f"{settings.API_PREFIX}/audio",
    tags=["audio"]
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "device": settings.WHISPERX_DEVICE,
        "diarization_enabled": settings.ENABLE_DIARIZATION,
        "api_version": settings.API_VERSION
    }


@app.get(f"{settings.API_PREFIX}/models")
async def list_models():
    """List available models (OpenAI-compatible)"""
    models = [
        {
            "id": "whisper-1",
            "object": "model",
            "created": 1677610602,
            "owned_by": "openai"
        },
        {
            "id": "large-v3",
            "object": "model",
            "created": 1677610602,
            "owned_by": "whisperx"
        },
        {
            "id": "large-v2",
            "object": "model",
            "created": 1677610602,
            "owned_by": "whisperx"
        },
        {
            "id": "medium",
            "object": "model",
            "created": 1677610602,
            "owned_by": "whisperx"
        },
        {
            "id": "small",
            "object": "model",
            "created": 1677610602,
            "owned_by": "whisperx"
        },
        {
            "id": "base",
            "object": "model",
            "created": 1677610602,
            "owned_by": "whisperx"
        }
    ]
    return {"data": models, "object": "list"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        workers=settings.WORKERS
    )
