"""
Vector Store Service - Handles ChromaDB operations (Modern API)
"""
import os
import uuid
from typing import List, Dict, Any, Optional
import chromadb


class VectorStoreService:
    """Service for managing vector database operations with ChromaDB (v0.4+)"""

    def __init__(self, db_path: str = "./data/chroma_db"):
        """
        Initialize Vector Store Service
        
        Args:
            db_path: Path to store ChromaDB data
        """
        self.db_path = db_path
        os.makedirs(db_path, exist_ok=True)

        # ✅ Modern Chroma client (persistent)
        self.client = chromadb.PersistentClient(path=db_path)

        self.collection = None

    def get_or_create_collection(self, collection_name: str = "documents"):
        """
        Get or create a collection
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Collection object
        """
        try:
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            return self.collection

        except Exception as e:
            raise RuntimeError(f"[VectorStore] Error creating collection: {str(e)}")

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None
    ):
        """
        Add documents to the vector store
        
        Args:
            documents: List of document texts
            metadatas: Optional metadata list
            ids: Optional IDs (auto-generated if not provided)
        """
        if not self.collection:
            self.get_or_create_collection()

        try:
            # ✅ Fix: prevent overwriting by generating unique IDs
            if ids is None:
                ids = [str(uuid.uuid4()) for _ in documents]

            if metadatas is None:
                metadatas = [{} for _ in documents]

            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

        except Exception as e:
            raise RuntimeError(f"[VectorStore] Error adding documents: {str(e)}")

    def query(self, query_text: str, n_results: int = 5) -> Dict[str, Any]:
        """
        Query the vector store
        
        Args:
            query_text: Query string
            n_results: Number of results
            
        Returns:
            Query results
        """
        if not self.collection:
            self.get_or_create_collection()

        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results
            )
            return results

        except Exception as e:
            raise RuntimeError(f"[VectorStore] Error querying: {str(e)}")

    def delete_all(self):
        """Delete all documents from collection"""
        if not self.collection:
            return

        try:
            data = self.collection.get()

            if data and data.get("ids"):
                self.collection.delete(ids=data["ids"])

        except Exception as e:
            raise RuntimeError(f"[VectorStore] Error deleting documents: {str(e)}")

    def reset_collection(self, collection_name: str = "documents"):
        """
        Completely delete and recreate collection
        """
        try:
            self.client.delete_collection(name=collection_name)
        except Exception:
            pass  # Ignore if doesn't exist

        self.collection = self.client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def health_check(self) -> bool:
        """
        Check if vector store is healthy
        """
        try:
            self.get_or_create_collection()
            return True
        except Exception:
            return False