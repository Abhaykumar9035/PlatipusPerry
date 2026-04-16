"""
Memory Service - Handles user memory and conversation context with Mem0
"""
import json
import os
from typing import Dict, List, Any
from datetime import datetime


class MemoryService:
    """Service for managing conversation memory"""

    def __init__(self, memory_file: str = "./data/memory.json"):
        """
        Initialize Memory Service
        
        Args:
            memory_file: Path to store memory data
        """
        self.memory_file = memory_file
        os.makedirs(os.path.dirname(memory_file), exist_ok=True)
        self.memory_data = self._load_memory()

    def _load_memory(self) -> Dict[str, Any]:
        """Load memory from file"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {"conversations": [], "user_facts": []}
        return {"conversations": [], "user_facts": []}

    def _save_memory(self):
        """Save memory to file"""
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory_data, f, indent=2)
        except Exception as e:
            raise RuntimeError(f"Error saving memory: {str(e)}")

    def add_conversation(self, user_message: str, assistant_message: str, metadata: Dict = None) -> Dict:
        """
        Add a conversation turn to memory
        
        Args:
            user_message: User's message
            assistant_message: Assistant's response
            metadata: Optional metadata
            
        Returns:
            Conversation entry
        """
        conversation_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_message": user_message,
            "assistant_message": assistant_message,
            "metadata": metadata or {}
        }
        
        self.memory_data["conversations"].append(conversation_entry)
        self._save_memory()
        return conversation_entry

    def add_user_fact(self, fact: str, importance: int = 5) -> Dict:
        """
        Add a fact about the user
        
        Args:
            fact: Fact about the user
            importance: Importance score (1-10)
            
        Returns:
            Fact entry
        """
        fact_entry = {
            "fact": fact,
            "importance": importance,
            "added_at": datetime.now().isoformat()
        }
        
        self.memory_data["user_facts"].append(fact_entry)
        self._save_memory()
        return fact_entry

    def get_recent_conversations(self, limit: int = 5) -> List[Dict]:
        """
        Get recent conversations
        
        Args:
            limit: Number of conversations to return
            
        Returns:
            List of recent conversations
        """
        return self.memory_data["conversations"][-limit:]

    def get_user_facts(self) -> List[str]:
        """
        Get all user facts
        
        Returns:
            List of user facts
        """
        # Sort by importance
        sorted_facts = sorted(
            self.memory_data["user_facts"],
            key=lambda x: x.get("importance", 0),
            reverse=True
        )
        return [fact["fact"] for fact in sorted_facts]

    def build_context(self, limit: int = 5) -> str:
        """
        Build context from memory for the chat system
        
        Args:
            limit: Number of recent conversations to include
            
        Returns:
            Formatted context string
        """
        context = "## Previous Conversations\n"
        
        recent = self.get_recent_conversations(limit)
        for conv in recent:
            context += f"User: {conv['user_message']}\n"
            context += f"Assistant: {conv['assistant_message']}\n\n"
        
        facts = self.get_user_facts()
        if facts:
            context += "## User Facts\n"
            for fact in facts[:3]:  # Top 3 facts
                context += f"- {fact}\n"
        
        return context

    def clear_memory(self):
        """Clear all memory"""
        self.memory_data = {"conversations": [], "user_facts": []}
        self._save_memory()

    def health_check(self) -> bool:
        """
        Check if memory service is working
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            self._save_memory()
            return True
        except Exception:
            return False
