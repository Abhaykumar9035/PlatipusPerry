import json
import uuid
from datetime import datetime
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from .llm import LLMService

class Fact(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    type: str  # user_preference | goal | identity | context
    confidence: float
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source_message: str

class FactExtractor:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service
        self.system_prompt = (
            "You are a specialized Memory Extraction Unit. Your goal is to identify permanent, "
            "high-value facts about the user from the conversation. "
            "Ignore temporary states (like 'I am hungry') and focus on long-term traits, "
            "preferences, or goals (like 'I am a software engineer' or 'I want to learn React').\n\n"
            "Return ONLY a JSON object with this structure:\n"
            "{\"facts\": [{\"content\": \"...\", \"type\": \"...\", \"confidence\": 0.9}]}"
        )

    def extract(self, user_input: str, assistant_response: str) -> List[Fact]:
        text_to_analyze = f"User: {user_input}\nAssistant: {assistant_response}"
        
        try:
            response_text = self.llm.generate(
                prompt=f"Extract facts from this interaction:\n{text_to_analyze}",
                system_prompt=self.system_prompt
            )
            
            # Remove potential markdown formatting from LLM
            clean_json = response_text.strip().replace("```json", "").replace("```", "")
            data = json.loads(clean_json)
            
            extracted_facts = []
            for item in data.get("facts", []):
                fact = Fact(
                    content=item["content"],
                    type=item.get("type", "context"),
                    confidence=item.get("confidence", 0.8),
                    source_message=user_input
                )
                extracted_facts.append(fact)
            return extracted_facts
        except Exception as e:
            print(f"Fact Extraction Error: {e}")
            return []