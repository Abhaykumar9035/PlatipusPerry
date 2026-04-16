"""
Configuration module for the chatbot backend
"""
import os
from typing import Dict, Any


class Config:
    """Configuration class with all settings"""
    
    # Environment
    ENV = os.getenv("ENV", "development")
    DEBUG = ENV == "development"
    
    # Server
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    # Ollama
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    LLM_MODEL = os.getenv("LLM_MODEL", "llama3")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
    DB_PATH = os.path.join(DATA_DIR, "chroma_db")
    MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
    
    # Ensure directories exist
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(DB_PATH, exist_ok=True)
    
    @staticmethod
    def get_as_dict() -> Dict[str, Any]:
        """Get all configuration as dictionary"""
        return {
            "ollama_url": Config.OLLAMA_URL,
            "llm_model": Config.LLM_MODEL,
            "embedding_model": Config.EMBEDDING_MODEL,
            "db_path": Config.DB_PATH,
            "memory_file": Config.MEMORY_FILE,
        }


# Export config instance
config = Config()
