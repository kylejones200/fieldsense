"""Abstract base classes for LLM and vector store backends."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from fieldsense.core.models import RetrievedDocument


class LLMBackend(ABC):
    """Abstract base class for LLM backends."""
    
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs
    ) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional backend-specific parameters
            
        Returns:
            Generated text response
        """
        pass
    
    @abstractmethod
    async def check_health(self) -> Dict[str, Any]:
        """Check if the LLM backend is healthy and accessible."""
        pass


class VectorStoreBackend(ABC):
    """Abstract base class for vector store backends."""
    
    @abstractmethod
    async def search(
        self,
        query: str,
        num_results: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> List[RetrievedDocument]:
        """
        Search the vector store for relevant documents.
        
        Args:
            query: Search query text
            num_results: Number of results to return
            filters: Optional metadata filters
            **kwargs: Additional backend-specific parameters
            
        Returns:
            List of retrieved documents
        """
        pass
    
    @abstractmethod
    async def get_embeddings(self, text: str) -> List[float]:
        """
        Get embeddings for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        pass
    
    @abstractmethod
    async def check_health(self) -> Dict[str, Any]:
        """Check if the vector store backend is healthy and accessible."""
        pass

