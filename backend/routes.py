"""
API Routes for the chatbot
"""
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from services import ChatService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Global chat service instance
chat_service: Optional[ChatService] = None


def init_chat_service(service: ChatService):
    """Initialize the chat service"""
    global chat_service
    chat_service = service


class ChatRequest(BaseModel):
    """Chat request model"""
    message: str
    system_prompt: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    status: str
    message: str
    context_used: bool = False
    num_context_docs: int = 0


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    llm: bool
    embeddings: bool
    vector_store: bool
    memory: bool


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint - Process user message and return response
    
    Args:
        request: ChatRequest containing user message
        
    Returns:
        ChatResponse with assistant's response
    """
    if not chat_service:
        logger.error("Chat service not initialized")
        raise HTTPException(status_code=500, detail="Chat service not initialized")
    
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        logger.info(f"Processing chat message: {request.message[:50]}...")
        result = chat_service.chat(request.message, request.system_prompt)
        return ChatResponse(**result)
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint - Check status of all services
    
    Returns:
        HealthResponse with status of each component
    """
    if not chat_service:
        logger.error("Chat service not initialized")
        raise HTTPException(status_code=500, detail="Chat service not initialized")
    
    try:
        health_status = chat_service.health_check()
        all_healthy = all(health_status.values())
        
        return HealthResponse(
            status="healthy" if all_healthy else "degraded",
            **health_status
        )
    except Exception as e:
        logger.error(f"Error in health check: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
async def clear_all():
    """
    Clear all data endpoint
    
    Returns:
        Success message
    """
    if not chat_service:
        raise HTTPException(status_code=500, detail="Chat service not initialized")
    
    try:
        chat_service.clear_all()
        return {"status": "success", "message": "All data cleared"}
    except Exception as e:
        logger.error(f"Error clearing data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
