"""Base Agent class for all AI agents"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime
from app.core.logging import app_logger
from app.db.vector_store import vector_store


class BaseAgent(ABC):
    """Abstract base class for all AI agents"""
    
    def __init__(self, agent_type: str, description: str):
        self.agent_type = agent_type
        self.description = description
        self.logger = app_logger
        self.vector_store = vector_store
        self.capabilities: List[str] = []
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task
        
        Args:
            input_data: Input parameters for the agent
            
        Returns:
            Dictionary containing the results
        """
        pass
    
    async def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        Validate input data before execution
        
        Args:
            input_data: Input parameters to validate
            
        Returns:
            True if valid, raises exception otherwise
        """
        if not isinstance(input_data, dict):
            raise ValueError("Input data must be a dictionary")
        return True
    
    async def pre_execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Pre-execution hook for setup tasks
        
        Args:
            input_data: Input parameters
            
        Returns:
            Modified input data if needed
        """
        self.logger.info(f"[{self.agent_type}] Starting execution")
        await self.validate_input(input_data)
        return input_data
    
    async def post_execute(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Post-execution hook for cleanup and logging
        
        Args:
            result: Execution results
            
        Returns:
            Modified results if needed
        """
        self.logger.info(f"[{self.agent_type}] Execution completed")
        return result
    
    async def handle_error(self, error: Exception) -> Dict[str, Any]:
        """
        Handle errors during execution
        
        Args:
            error: The exception that occurred
            
        Returns:
            Error response dictionary
        """
        self.logger.error(f"[{self.agent_type}] Error: {str(error)}")
        return {
            "success": False,
            "error": str(error),
            "agent_type": self.agent_type,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point to run the agent
        
        Args:
            input_data: Input parameters
            
        Returns:
            Execution results
        """
        try:
            # Pre-execution
            processed_input = await self.pre_execute(input_data)
            
            # Execute main task
            result = await self.execute(processed_input)
            
            # Post-execution
            final_result = await self.post_execute(result)
            
            return {
                "success": True,
                "data": final_result,
                "agent_type": self.agent_type,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return await self.handle_error(e)
    
    def get_info(self) -> Dict[str, Any]:
        """Get agent information"""
        return {
            "agent_type": self.agent_type,
            "description": self.description,
            "capabilities": self.capabilities,
            "available": True
        }
    
    async def store_memory(self, collection: str, content: str, metadata: Dict[str, Any], doc_id: str):
        """Store information in vector database"""
        try:
            self.vector_store.add_documents(
                collection_name=collection,
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id]
            )
        except Exception as e:
            self.logger.error(f"Error storing memory: {e}")
    
    async def retrieve_memory(self, collection: str, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Retrieve information from vector database"""
        try:
            results = self.vector_store.query_documents(
                collection_name=collection,
                query_texts=[query],
                n_results=n_results
            )
            return results
        except Exception as e:
            self.logger.error(f"Error retrieving memory: {e}")
            return []
