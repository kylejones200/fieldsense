"""OpenAI backend implementation."""

import os
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from fieldsense.backends.base import LLMBackend, VectorStoreBackend
from fieldsense.core.models import RetrievedDocument
import logging

logger = logging.getLogger(__name__)


class OpenAILLMBackend(LLMBackend):
    """OpenAI LLM backend implementation."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        base_url: Optional[str] = None
    ):
        """
        Initialize OpenAI LLM backend.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model name to use
            base_url: Optional base URL for custom endpoints
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        self.model = model
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=base_url)
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        **kwargs
    ) -> str:
        """Generate response using OpenAI API."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    async def check_health(self) -> Dict[str, Any]:
        """Check OpenAI API health."""
        try:
            # Simple test call
            await self.client.models.list()
            return {"connected": True, "status": "healthy"}
        except Exception as e:
            return {"connected": False, "status": "error", "error": str(e)}


class OpenAIEmbeddingBackend(VectorStoreBackend):
    """OpenAI embedding backend for vector search."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        embedding_model: str = "text-embedding-3-small",
        base_url: Optional[str] = None,
        # Simple in-memory vector store for demo
        documents: Optional[List[Dict[str, Any]]] = None
    ):
        """
        Initialize OpenAI embedding backend.
        
        Args:
            api_key: OpenAI API key
            embedding_model: Embedding model to use
            base_url: Optional base URL for custom endpoints
            documents: Optional pre-loaded documents for in-memory search
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required.")
        
        self.embedding_model = embedding_model
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=base_url)
        self.documents = documents or []
        self._embeddings_cache = {}
    
    async def get_embeddings(self, text: str) -> List[float]:
        """Get embeddings for text using OpenAI."""
        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error getting embeddings: {e}")
            raise
    
    async def search(
        self,
        query: str,
        num_results: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> List[RetrievedDocument]:
        """
        Search documents using cosine similarity.
        
        Note: This is a simple in-memory implementation.
        For production, use a proper vector database like Pinecone, Weaviate, or Qdrant.
        """
        if not self.documents:
            logger.warning("No documents loaded. Returning empty results.")
            return []
        
        # Get query embedding
        query_embedding = await self.get_embeddings(query)
        
        # Calculate similarities
        similarities = []
        for doc in self.documents:
            doc_embedding = doc.get("embedding")
            if not doc_embedding:
                # Generate embedding if not cached
                doc_embedding = await self.get_embeddings(doc.get("content", ""))
                doc["embedding"] = doc_embedding
            
            # Cosine similarity
            similarity = self._cosine_similarity(query_embedding, doc_embedding)
            similarities.append((similarity, doc))
        
        # Sort by similarity and return top results
        similarities.sort(key=lambda x: x[0], reverse=True)
        results = []
        
        for score, doc in similarities[:num_results]:
            results.append(RetrievedDocument(
                content=doc.get("content", ""),
                source=doc.get("source", "Unknown"),
                relevance_score=float(score),
                metadata=doc.get("metadata", {})
            ))
        
        return results
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        import math
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(a * a for a in vec2))
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        return dot_product / (magnitude1 * magnitude2)
    
    async def check_health(self) -> Dict[str, Any]:
        """Check embedding API health."""
        try:
            # Test embedding generation
            await self.get_embeddings("test")
            return {"connected": True, "status": "healthy"}
        except Exception as e:
            return {"connected": False, "status": "error", "error": str(e)}
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents to the in-memory store."""
        self.documents.extend(documents)
    
    def clear_documents(self):
        """Clear all documents from the store."""
        self.documents.clear()
        self._embeddings_cache.clear()

