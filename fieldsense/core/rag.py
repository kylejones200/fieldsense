"""RAG (Retrieval-Augmented Generation) engine."""

from typing import List, Optional
from fieldsense.backends.base import LLMBackend, VectorStoreBackend
from fieldsense.core.models import RetrievedDocument
import logging

logger = logging.getLogger(__name__)


class RAGEngine:
    """RAG engine that combines retrieval and generation."""
    
    def __init__(
        self,
        llm_backend: LLMBackend,
        vector_store_backend: VectorStoreBackend,
        system_prompt: Optional[str] = None,
        max_retrieval_results: int = 5
    ):
        """
        Initialize RAG engine.
        
        Args:
            llm_backend: LLM backend for generation
            vector_store_backend: Vector store backend for retrieval
            system_prompt: Optional system prompt for the LLM
            max_retrieval_results: Maximum number of documents to retrieve
        """
        self.llm_backend = llm_backend
        self.vector_store_backend = vector_store_backend
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.max_retrieval_results = max_retrieval_results
    
    async def query(
        self,
        query_text: str,
        context: Optional[dict] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024
    ) -> tuple[str, List[RetrievedDocument]]:
        """
        Process a query using RAG.
        
        Args:
            query_text: The user's query
            context: Optional additional context (e.g., turbine info)
            temperature: LLM temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Tuple of (response_text, retrieved_documents)
        """
        # Enhance query with context if provided
        enhanced_query = self._enhance_query(query_text, context)
        
        # Step 1: Retrieve relevant documents
        logger.info("Retrieving relevant documents...")
        retrieved_docs = await self.vector_store_backend.search(
            query=enhanced_query,
            num_results=self.max_retrieval_results
        )
        
        # Step 2: Build RAG prompt
        rag_prompt = self._build_rag_prompt(enhanced_query, retrieved_docs)
        
        # Step 3: Generate response
        logger.info("Generating response...")
        response_text = await self.llm_backend.generate(
            prompt=rag_prompt,
            system_prompt=self.system_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response_text, retrieved_docs
    
    def _enhance_query(self, query: str, context: Optional[dict] = None) -> str:
        """Enhance query with additional context."""
        if not context:
            return query
        
        context_parts = []
        if context.get("turbine_model"):
            context_parts.append(f"Turbine Model: {context['turbine_model']}")
        if context.get("error_codes"):
            error_codes = context["error_codes"]
            if isinstance(error_codes, list):
                context_parts.append(f"Error Codes: {', '.join(error_codes)}")
        if context.get("current_status"):
            context_parts.append(f"Current Status: {context['current_status']}")
        
        if context_parts:
            return f"{query}\n\nContext: {'; '.join(context_parts)}"
        
        return query
    
    def _build_rag_prompt(
        self,
        query: str,
        documents: List[RetrievedDocument]
    ) -> str:
        """Build RAG prompt with retrieved context."""
        if not documents:
            return query
        
        context_text = "\n\n".join([
            f"[Source: {doc.source}]\n{doc.content}"
            for doc in documents
        ])
        
        prompt = f"""Based on the following documentation and guides, please answer the technician's question.

CONTEXT DOCUMENTATION:
{context_text}

TECHNICIAN'S QUESTION:
{query}

Please provide:
1. A clear, step-by-step answer
2. Any relevant safety warnings
3. References to specific documentation sections
4. Suggestions for what to do if the issue persists

If you're not confident about the answer, indicate that the technician should consult an expert."""
        
        return prompt
    
    def _default_system_prompt(self) -> str:
        """Get the default system prompt."""
        return """You are an expert AI assistant helping wind turbine field technicians troubleshoot and resolve issues.

Your role:
- Provide clear, step-by-step guidance based on official documentation
- Prioritize safety in all recommendations
- Be specific and actionable
- Cite your sources when possible
- Admit uncertainty and recommend expert consultation when needed
- Use technical terminology when appropriate but explain complex concepts

Guidelines:
- Always start with safety considerations
- Break down complex procedures into simple steps
- Suggest tools or parts that might be needed
- Mention relevant error codes or symptoms
- Provide time estimates when possible
- Recommend preventive measures"""

