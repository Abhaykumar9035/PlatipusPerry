"""
Main FastAPI application
"""
import logging
import sys
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Add backend to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import config
from routes import router, init_chat_service
from services import ChatService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for app startup and shutdown
    """
    # Startup
    logger.info("🚀 Starting Chatbot Application...")
    logger.info(f"Environment: {config.ENV}")
    logger.info(f"Ollama URL: {config.OLLAMA_URL}")
    logger.info(f"LLM Model: {config.LLM_MODEL}")
    logger.info(f"Embedding Model: {config.EMBEDDING_MODEL}")
    logger.info(f"Data Directory: {config.DATA_DIR}")
    
    try:
        # Initialize chat service
        chat_service = ChatService(config.get_as_dict())
        init_chat_service(chat_service)
        logger.info("✅ Chat service initialized successfully")
        
        # Health check
        health = chat_service.health_check()
        logger.info(f"Service Health: {health}")
        
    except Exception as e:
        logger.error(f"❌ Error initializing chat service: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Chatbot Application...")


# Create FastAPI app
app = FastAPI(
    title="Local Chatbot API",
    description="A fully local chatbot with LLM, embeddings, and memory",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router, prefix="/api")


# (Optional) API root endpoint instead of "/"
@app.get("/api")
async def api_root():
    return {
        "message": "Local Chatbot API",
        "docs": "/docs",
        "health": "/api/health",
        "chat": "/api/chat"
    }


# Mount frontend (THIS serves index.html at "/")
frontend_path = Path(__file__).parent.parent / "frontend"

if frontend_path.exists():
    logger.info(f"Mounting frontend from {frontend_path}")
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")
else:
    logger.warning(f"Frontend directory not found at {frontend_path}")

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting server on {config.HOST}:{config.PORT}")
    uvicorn.run(
        "app:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level="info"
    )
