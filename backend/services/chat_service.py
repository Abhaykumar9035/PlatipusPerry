"""
Chat Service - Orchestrates all components for chat functionality
"""
import logging
from typing import Dict, Any
from .llm import LLMService
from .embeddings import EmbeddingsService
from .vector_store import VectorStoreService
from .memory import MemoryService

logger = logging.getLogger(__name__)


class ChatService:
    """Main orchestration service for chat functionality"""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize Chat Service with all components
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Initialize all services
        self.llm = LLMService(
            model_name=self.config.get("llm_model", "llama3"),
            base_url=self.config.get("ollama_url", "http://localhost:11434")
        )
        
        self.embeddings = EmbeddingsService(
            model_name=self.config.get("embedding_model", "nomic-embed-text"),
            base_url=self.config.get("ollama_url", "http://localhost:11434")
        )
        
        self.vector_store = VectorStoreService(
            db_path=self.config.get("db_path", "./data/chroma_db")
        )
        self.vector_store.get_or_create_collection()
        
        self.memory = MemoryService(
            memory_file=self.config.get("memory_file", "./data/memory.json")
        )

    def chat(self, user_message: str, system_prompt: str = None) -> Dict[str, Any]:
        """
        Process a chat message and return response
        
        Args:
            user_message: User's message
            system_prompt: Optional system prompt
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Generate embedding for the user message
            logger.info(f"Embedding user message: {user_message[:50]}...")
            user_embedding = self.embeddings.embed(user_message)
            
            # Query vector store for relevant context
            logger.info("Querying vector store for context...")
            query_results = self.vector_store.query(user_message, n_results=3)
            
            # Extract relevant documents
            relevant_docs = query_results.get("documents", [[]])[0]
            relevant_context = "\n".join(relevant_docs) if relevant_docs else ""
            
            # Get memory context
            logger.info("Building memory context...")
            memory_context = self.memory.build_context(limit=3)
            
            # Build enhanced prompt
            enhanced_prompt = self._build_prompt(
                user_message,
                relevant_context,
                memory_context,
                system_prompt
            )
            
            # Generate response
            logger.info("Generating response from LLM...")
            response = self.llm.generate(enhanced_prompt, system_prompt)
            
            # Store in memory
            logger.info("Storing conversation in memory...")
            self.memory.add_conversation(user_message, response)
            
            # Store in vector database for future retrieval
            logger.info("Storing in vector database...")
            self.vector_store.add_documents(
                documents=[user_message, response],
                metadatas=[
                    {"type": "user_message"},
                    {"type": "assistant_response"}
                ]
            )
            
            return {
                "status": "success",
                "message": response,
                "context_used": len(relevant_docs) > 0,
                "num_context_docs": len(relevant_docs)
            }
        
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            return {
                "status": "error",
                "message": f"Error processing chat: {str(e)}",
                "context_used": False
            }

    def _build_prompt(self, user_message: str, context: str, memory: str, system_prompt: str = None) -> str:
        """
        Build an enhanced prompt with context and memory
        
        Args:
            user_message: Original user message
            context: Retrieved context from vector store
            memory: Memory context
            system_prompt: Optional system prompt
            
        Returns:
            Enhanced prompt string
        """
        prompt = ""
        
        if memory:
            prompt += f"{memory}\n\n"
        
        if context:
            prompt += f"## Relevant Information\n{context}\n\n"
        
        prompt += f"User Message: {user_message}"
        
        return prompt

    def health_check(self) -> Dict[str, Any]:
        """
        Check health of all components
        
        Returns:
            Health status of all services
        """
        return {
            "llm": self.llm.health_check(),
            "embeddings": self.embeddings.health_check(),
            "vector_store": self.vector_store.health_check(),
            "memory": self.memory.health_check()
        }

    def clear_all(self):
        """Clear all data"""
        try:
            self.vector_store.delete_all()
            self.memory.clear_memory()
            logger.info("All data cleared")
        except Exception as e:
            logger.error(f"Error clearing data: {str(e)}")
