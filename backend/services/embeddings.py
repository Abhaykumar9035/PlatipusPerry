"""
Embeddings Service - Handles text embedding via Ollama
"""
from typing import List
from ollama import Client


class EmbeddingsService:
    """Service for generating embeddings using Ollama"""

    def __init__(self, model_name: str = "nomic-embed-text", base_url: str = "http://localhost:11434"):
        """
        Initialize Embeddings Service
        
        Args:
            model_name: Name of the embedding model
            base_url: Ollama server base URL
        """
        self.model_name = model_name
        self.base_url = base_url
        self.client = Client(host=base_url)

    def embed(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        try:
            response = self.client.embeddings(
                model=self.model_name,
                prompt=text
            )
            return response["embedding"]
        except Exception as e:
            raise RuntimeError(f"Error generating embedding: {str(e)}")

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        for text in texts:
            try:
                embedding = self.embed(text)
                embeddings.append(embedding)
            except Exception as e:
                raise RuntimeError(f"Error in batch embedding: {str(e)}")
        return embeddings

    def health_check(self) -> bool:
        """
        Check if embedding model is available
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            self.client.embeddings(model=self.model_name, prompt="test")
            return True
        except Exception:
            return False
