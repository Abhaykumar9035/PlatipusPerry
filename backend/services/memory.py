"""
Memory Service - Handles user memory, pruning, and conversation context
"""
import json
import os
from typing import Dict, List, Any
from datetime import datetime
import uuid

class MemoryService:
    def __init__(self, memory_file: str = "./data/memory.json", prune_threshold: int = 10):
        self.memory_file = memory_file
        self.prune_threshold = prune_threshold
        os.makedirs(os.path.dirname(memory_file), exist_ok=True)
        self.memory_data = self._load_memory()

    def _load_memory(self) -> Dict[str, Any]:
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {"conversations": [], "user_facts": [], "summaries": []}

    def _save_memory(self):
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory_data, f, indent=2)
        except Exception as e:
            raise RuntimeError(f"Error saving memory: {str(e)}")

    def add_conversation(self, user_message: str, assistant_message: str, metadata: Dict = None) -> Dict:
        entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "user_message": user_message,
            "assistant_message": assistant_message,
            "metadata": metadata or {}
        }
        self.memory_data["conversations"].append(entry)
        self._save_memory()
        return entry

    def add_user_fact(self, fact_data: Dict) -> Dict:
        """Stores a structured fact extracted by the FactExtractor"""
        self.memory_data["user_facts"].append(fact_data)
        self._save_memory()
        return fact_data

    def prune_memory(self, llm_service) -> bool:
        """
        Check if conversations exceed threshold. If so, summarize the oldest ones 
        and remove them to prevent uncontrolled context growth.
        """
        convs = self.memory_data["conversations"]
        if len(convs) <= self.prune_threshold:
            return False

        # Keep the 5 most recent, summarize the rest
        keep_count = 5
        to_summarize = convs[:-keep_count]
        
        text_to_summarize = "\n".join([f"User: {c['user_message']}\nAI: {c['assistant_message']}" for c in to_summarize])
        
        prompt = f"Briefly summarize the following conversation history. Focus on the main topics discussed:\n{text_to_summarize}"
        summary = llm_service.generate(prompt=prompt, system_prompt="You are an AI summarizing past conversations context.")
        
        summary_entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "summary": summary,
            "linked_facts": [] # Can be populated by the graph logic later
        }
        
        self.memory_data["summaries"].append(summary_entry)
        self.memory_data["conversations"] = convs[-keep_count:]
        self._save_memory()
        return True

    def get_recent_conversations(self, limit: int = 5) -> List[Dict]:
        return self.memory_data["conversations"][-limit:]

    def get_all_facts(self) -> List[Dict]:
        return self.memory_data["user_facts"]