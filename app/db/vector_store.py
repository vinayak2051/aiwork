"""Vector database integration with ChromaDB"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.core.logging import app_logger


class VectorStore:
    """ChromaDB vector store for embeddings and semantic search"""
    
    def __init__(self):
        self.client = chromadb.Client(ChromaSettings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=settings.CHROMA_PERSIST_DIRECTORY
        ))
        app_logger.info("ChromaDB client initialized")
    
    def get_or_create_collection(self, name: str, metadata: Optional[Dict] = None):
        """Get or create a collection"""
        try:
            collection = self.client.get_or_create_collection(
                name=name,
                metadata=metadata or {}
            )
            app_logger.info(f"Collection '{name}' ready")
            return collection
        except Exception as e:
            app_logger.error(f"Error creating collection: {e}")
            raise
    
    def add_documents(
        self,
        collection_name: str,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ):
        """Add documents to a collection"""
        collection = self.get_or_create_collection(collection_name)
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        app_logger.info(f"Added {len(documents)} documents to '{collection_name}'")
    
    def query_documents(
        self,
        collection_name: str,
        query_texts: List[str],
        n_results: int = 5,
        where: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Query documents using semantic search"""
        collection = self.get_or_create_collection(collection_name)
        results = collection.query(
            query_texts=query_texts,
            n_results=n_results,
            where=where
        )
        return results
    
    def delete_collection(self, name: str):
        """Delete a collection"""
        try:
            self.client.delete_collection(name=name)
            app_logger.info(f"Deleted collection '{name}'")
        except Exception as e:
            app_logger.error(f"Error deleting collection: {e}")
    
    def update_document(
        self,
        collection_name: str,
        document_id: str,
        document: str,
        metadata: Dict[str, Any]
    ):
        """Update a document in a collection"""
        collection = self.get_or_create_collection(collection_name)
        collection.update(
            ids=[document_id],
            documents=[document],
            metadatas=[metadata]
        )
        app_logger.info(f"Updated document {document_id} in '{collection_name}'")


# Global vector store instance
vector_store = VectorStore()
