"""Basic usage example of the First Time Right library."""

import asyncio
import os
from fieldsense import (
    TroubleshootingAssistant,
    RAGEngine,
    TechnicianQuery,
    TurbineContext
)
from fieldsense.backends.openai_backend import OpenAILLMBackend, OpenAIEmbeddingBackend


async def main():
    """Example usage of the library."""
    
    # Initialize backends
    # Make sure OPENAI_API_KEY is set in your environment
    llm_backend = OpenAILLMBackend(model="gpt-4o-mini")
    vector_store_backend = OpenAIEmbeddingBackend()
    
    # Add some sample documents to the vector store
    sample_docs = [
        {
            "content": "When troubleshooting generator issues, first check the circuit breaker status. If tripped, investigate the cause before resetting.",
            "source": "Generator Maintenance Manual v2.3 - Section 4.2",
            "metadata": {"chapter": "Electrical Systems", "page": 42}
        },
        {
            "content": "Safety Protocol: Always ensure the turbine is in a safe state before performing maintenance. Lock out/tag out procedures must be followed.",
            "source": "Safety Guidelines - Electrical Work",
            "metadata": {"category": "safety", "priority": "critical"}
        },
        {
            "content": "Diagnostic Procedure for Error Code E-301: This indicates a generator communication fault. Step 1: Check all cable connections. Step 2: Test cable continuity.",
            "source": "Troubleshooting Guide - Communication Errors",
            "metadata": {"error_code": "E-301", "component": "generator"}
        }
    ]
    vector_store_backend.add_documents(sample_docs)
    
    # Initialize RAG engine
    rag_engine = RAGEngine(
        llm_backend=llm_backend,
        vector_store_backend=vector_store_backend
    )
    
    # Initialize assistant
    assistant = TroubleshootingAssistant(rag_engine=rag_engine)
    
    # Create a query
    query = TechnicianQuery(
        query_text="Generator is showing error code E-301, what should I check?",
        technician_id="tech_12345",
        turbine_context=TurbineContext(
            turbine_id="WT-001",
            turbine_model="GE 2.5-120",
            location="Iowa Wind Farm",
            error_codes=["E-301"],
            current_status="offline"
        )
    )
    
    # Process the query
    print("Processing query...")
    response = await assistant.process_query(query)
    
    # Display results
    print(f"\nResponse: {response.response_text}")
    print(f"\nConfidence Score: {response.confidence_score}")
    print(f"\nRetrieved Documents: {len(response.retrieved_documents)}")
    for doc in response.retrieved_documents:
        print(f"  - {doc.source} (score: {doc.relevance_score:.2f})")
    
    if response.suggested_actions:
        print(f"\nSuggested Actions:")
        for action in response.suggested_actions:
            print(f"  - {action}")
    
    if response.safety_warnings:
        print(f"\nSafety Warnings:")
        for warning in response.safety_warnings:
            print(f"  - {warning}")
    
    print(f"\nRequires Expert: {response.requires_expert}")


if __name__ == "__main__":
    asyncio.run(main())

