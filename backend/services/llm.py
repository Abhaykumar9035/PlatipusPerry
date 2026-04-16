"""
LLM Service - Handles all interactions with Ollama
"""
import os
from typing import Generator
from ollama import Client


class LLMService:
    """Service for managing LLM interactions via Ollama"""

    def __init__(self, model_name: str = "llama3", base_url: str = "http://localhost:11434"):
        """
        Initialize LLM Service
        
        Args:
            model_name: Name of the model to use
            base_url: Ollama server base URL
        """
        self.model_name = model_name
        self.base_url = base_url
        self.client = Client(host=base_url)

    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """
        Generate a response from the LLM
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt to guide behavior
            
        Returns:
            Generated response text
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                stream=False
            )
            return response["message"]["content"]
        except Exception as e:
            raise RuntimeError(f"Error generating response from LLM: {str(e)}")

    def generate_stream(self, prompt: str, system_prompt: str = None) -> Generator[str, None, None]:
        """
        Generate a streaming response from the LLM
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            
        Yields:
            Response chunks as they arrive
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                stream=True
            )
            
            for chunk in response:
                if "message" in chunk and "content" in chunk["message"]:
                    yield chunk["message"]["content"]
        except Exception as e:
            raise RuntimeError(f"Error in streaming response: {str(e)}")

    def health_check(self) -> bool:
        """
        Check if Ollama is running and model is available
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            self.client.list()
            return True
        except Exception:
            return False
