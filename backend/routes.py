"""
API Routes for the chatbot - Cognitive Architecture Version
"""
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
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

# --- Pydantic Models (V2 Compatible) ---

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
    conv_id: Optional[str] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    llm: bool
    embeddings: bool
    vector_store: bool
    memory: bool

# --- Chat Endpoints ---

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, background_tasks: BackgroundTasks):
    """
    Chat endpoint - Process user message and return response immediately.
    Triggers background cognitive processing.
    """
    if not chat_service:
        logger.error("Chat service not initialized")
        raise HTTPException(status_code=500, detail="Chat service not initialized")
    
    try:
        # 1. Get LLM response using Hybrid Retrieval (Fast Path)
        result = chat_service.chat(request.message, request.system_prompt)
        
        if result["status"] == "success":
            # 2. Fire and forget the heavy cognitive load (Extraction, Graph, Pruning)
            # This prevents the user from waiting for the LLM to run a second time for extraction
            background_tasks.add_task(
                chat_service.post_chat_processing, 
                request.message, 
                result["message"], 
                result["conv_id"]
            )
            
            return ChatResponse(
                status="success",
                message=result["message"],
                context_used=True,
                num_context_docs=result.get("num_context_docs", 0),
                conv_id=result["conv_id"]
            )
        else:
            raise HTTPException(status_code=500, detail=result["message"])

    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# --- Memory Exploration Endpoints (For UI) ---

@router.get("/memory/facts", response_model=List[Dict[str, Any]])
async def get_facts():
    """Returns all extracted facts for the UI"""
    if not chat_service:
        raise HTTPException(status_code=500, detail="Service not initialized")
    return chat_service.memory.get_all_facts()

@router.get("/memory/graph")
async def get_graph():
    """Returns the NetworkX graph in node-link format for the React UI"""
    if not chat_service:
        raise HTTPException(status_code=500, detail="Service not initialized")
    
    # This uses networkx.node_link_data internally to be JSON serializable
    try:
        import networkx as nx
        return nx.node_link_data(chat_service.memory_graph.graph)
    except Exception as e:
        logger.error(f"Error serializing graph: {str(e)}")
        return {"nodes": [], "links": []}

@router.get("/memory/conversations")
async def get_conversations(limit: int = 20):
    """Returns the most recent conversations (post-pruning)"""
    if not chat_service:
        raise HTTPException(status_code=500, detail="Service not initialized")
    return chat_service.memory.get_recent_conversations(limit=limit)

# --- Utility Endpoints ---

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check status of all local services"""
    if not chat_service:
        raise HTTPException(status_code=500, detail="Service not initialized")
    
    health_status = chat_service.health_check()
    all_healthy = all(health_status.values())
    
    return HealthResponse(
        status="healthy" if all_healthy else "degraded",
        **health_status
    )

@router.post("/clear")
async def clear_all():
    """Wipes all local data (Vectors, JSON Memory, and Graph)"""
    if not chat_service:
        raise HTTPException(status_code=500, detail="Service not initialized")
    
    try:
        chat_service.clear_all()
        # Also clear the graph specifically
        chat_service.memory_graph.graph.clear()
        chat_service.memory_graph._save()
        return {"status": "success", "message": "All local memory and vector data cleared."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))