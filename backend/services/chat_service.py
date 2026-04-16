"""
Chat Service - Orchestrates all components for cognitive chat functionality
"""
import logging
from typing import Dict, Any, List
from .llm import LLMService
from .embeddings import EmbeddingsService
from .vector_store import VectorStoreService
from .memory import MemoryService
from .fact_extractor import FactExtractor
from .memory_graph import MemoryGraph
from .retrieval_engine import RetrievalEngine

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        
        # Base Services
        self.llm = LLMService(
            model_name=self.config.get("llm_model", "llama3"),
            base_url=self.config.get("ollama_url", "http://localhost:11434")
        )
        self.embeddings = EmbeddingsService(
            model_name=self.config.get("embedding_model", "nomic-embed-text"),
            base_url=self.config.get("ollama_url", "http://localhost:11434")
        )
        self.vector_store = VectorStoreService(db_path=self.config.get("db_path", "./data/chroma_db"))
        self.memory = MemoryService(memory_file=self.config.get("memory_file", "./data/memory.json"))
        
        # Advanced Cognitive Services
        self.fact_extractor = FactExtractor(self.llm)
        self.memory_graph = MemoryGraph(storage_path="./data/memory_graph.json")
        self.retrieval_engine = RetrievalEngine(self.vector_store, self.memory_graph, self.memory)

    def chat(self, user_message: str, system_prompt: str = None) -> Dict[str, Any]:
        """Fast execution path for user response"""
        try:
            # 1. Hybrid Retrieval
            logger.info("Retrieving hybrid context...")
            enhanced_context = self.retrieval_engine.get_context(user_message)
            
            # 2. Build Prompt & Generate Response
            prompt = f"{enhanced_context}\n\nUser Message: {user_message}"
            logger.info("Generating response from LLM...")
            response = self.llm.generate(prompt, system_prompt)
            
            # 3. Store raw interaction immediately
            conv_entry = self.memory.add_conversation(user_message, response)
            self.vector_store.add_documents(
                documents=[user_message, response],
                metadatas=[{"type": "user_message", "id": conv_entry["id"]}, {"type": "assistant_response", "id": conv_entry["id"]}]
            )
            
            return {
                "status": "success",
                "message": response,
                "conv_id": conv_entry["id"]
            }
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            return {"status": "error", "message": f"Error processing chat: {str(e)}"}

    def post_chat_processing(self, user_message: str, assistant_response: str, conv_id: str):
        """
        Background task: Extracts facts, updates graph, and prunes memory.
        Designed to run asynchronously so the local user doesn't wait.
        """
        logger.info("Running background cognitive processing...")
        try:
            # 1. Extract Facts
            extracted_facts = self.fact_extractor.extract(user_message, assistant_response)
            
            # 2. Update Storage and Graph
            for fact in extracted_facts:
                # Convert Pydantic model to dict for storage
                fact_dict = fact.model_dump()
                self.memory.add_user_fact(fact_dict)
                
                # Add to NetworkX Graph
                self.memory_graph.add_fact_node(fact.id, metadata={"content": fact.content, "type": fact.type})
                
                # Link the fact to the conversation that spawned it
                self.memory_graph.link_nodes(fact.id, conv_id, relation="derived_from")
            
            # 3. Prune Memory if necessary
            was_pruned = self.memory.prune_memory(self.llm)
            if was_pruned:
                logger.info("Memory threshold reached. Old conversations summarized and pruned.")
                
        except Exception as e:
            logger.error(f"Error in background processing: {str(e)}")

    def health_check(self) -> Dict[str, Any]:
        return {
            "llm": self.llm.health_check(),
            "vector_store": self.vector_store.health_check()
        }