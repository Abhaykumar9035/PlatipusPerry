from typing import List, Dict, Any
from .vector_store import VectorStoreService
from .memory import MemoryService
from .memory_graph import MemoryGraph

class RetrievalEngine:
    def __init__(self, vector_store: VectorStoreService, memory_graph: MemoryGraph, memory: MemoryService):
        self.vector_store = vector_store
        self.graph = memory_graph
        self.memory = memory

    def get_context(self, query: str) -> str:
        """
        Retrieves context from three layers:
        1. Vector Store (Semantic similarity)
        2. Extracted Facts (User preferences/identity)
        3. Recent History (Immediate conversation flow)
        """
        # 1. Semantic Search from Vector DB
        vec_results = self.vector_store.query(query, n_results=3)
        documents = vec_results.get("documents", [[]])[0]

        # 2. Get Structured Facts
        facts = self.memory.get_all_facts()
        top_facts = facts[-5:] # Get the 5 most recent facts
        
        # 3. Get Recent Conversational History
        history = self.memory.get_recent_conversations(limit=3)
        
        # Format the final context string
        context_parts = []
        
        if top_facts:
            context_parts.append("## Known Facts about User")
            for f in top_facts:
                context_parts.append(f"- {f.get('content')}")

        if documents:
            context_parts.append("\n## Relevant Reference Material")
            context_parts.extend(documents)
            
        if history:
            context_parts.append("\n## Recent Conversation History")
            for h in history:
                context_parts.append(f"User: {h['user_message']}\nAssistant: {h['assistant_message']}")
            
        return "\n".join(context_parts)