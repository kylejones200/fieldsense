"""FastAPI application example using the First Time Right library."""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime
import logging
from typing import Dict, List

from fieldsense.core.models import (
    TechnicianQuery,
    AIResponse,
    FeedbackRequest,
    TroubleshootingSession,
    HealthCheck
)
from fieldsense.core.assistant import TroubleshootingAssistant
from fieldsense.core.rag import RAGEngine
from fieldsense.backends.openai_backend import OpenAILLMBackend, OpenAIEmbeddingBackend

logger = logging.getLogger(__name__)

# Global assistant instance
assistant: TroubleshootingAssistant = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan."""
    global assistant
    
    # Startup
    logger.info("Initializing FieldSense API...")
    
    # Initialize backends
    llm_backend = OpenAILLMBackend()
    vector_store_backend = OpenAIEmbeddingBackend()
    
    # Initialize RAG engine
    rag_engine = RAGEngine(
        llm_backend=llm_backend,
        vector_store_backend=vector_store_backend
    )
    
    # Initialize assistant
    assistant = TroubleshootingAssistant(rag_engine=rag_engine)
    
    logger.info("API initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title="FieldSense",
    description="AI-powered field technician assistant for troubleshooting",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "FieldSense API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    llm_health = await assistant.rag_engine.llm_backend.check_health()
    vector_health = await assistant.rag_engine.vector_store_backend.check_health()
    
    return HealthCheck(
        status="healthy" if (llm_health.get("connected") and vector_health.get("connected")) else "degraded",
        environment="production",
        llm_connected=llm_health.get("connected", False),
        vector_store_connected=vector_health.get("connected", False)
    )


@app.post("/api/v1/query", response_model=AIResponse, tags=["Troubleshooting"])
async def process_query(query: TechnicianQuery):
    """Process a technician's query and return AI-powered guidance."""
    try:
        response = await assistant.process_query(query)
        return response
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@app.get("/api/v1/session/{session_id}", response_model=TroubleshootingSession, tags=["Sessions"])
async def get_session(session_id: str):
    """Retrieve a troubleshooting session by ID."""
    session = assistant.get_session(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    return session


@app.get("/api/v1/sessions", response_model=List[TroubleshootingSession], tags=["Sessions"])
async def list_sessions(technician_id: str = None):
    """List all troubleshooting sessions, optionally filtered by technician."""
    return assistant.list_sessions(technician_id=technician_id)


@app.delete("/api/v1/session/{session_id}", tags=["Sessions"])
async def delete_session(session_id: str):
    """Delete a troubleshooting session."""
    if not assistant.delete_session(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    return {"status": "success", "message": "Session deleted"}


@app.post("/api/v1/feedback", tags=["Feedback"])
async def submit_feedback(feedback: FeedbackRequest):
    """Submit feedback on an AI response."""
    session = assistant.get_session(feedback.session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {feedback.session_id} not found"
        )
    
    session.feedback = feedback
    if feedback.issue_resolved:
        session.resolved = True
        session.ended_at = datetime.utcnow()
    
    logger.info(f"Feedback received for session {feedback.session_id}")
    return {
        "status": "success",
        "message": "Feedback recorded successfully",
        "session_id": feedback.session_id
    }


@app.get("/api/v1/stats", tags=["Analytics"])
async def get_statistics():
    """Get usage statistics and analytics."""
    sessions_list = assistant.list_sessions()
    total_sessions = len(sessions_list)
    resolved_sessions = sum(1 for s in sessions_list if s.resolved)
    total_queries = sum(len(s.queries) for s in sessions_list)
    avg_queries_per_session = total_queries / total_sessions if total_sessions > 0 else 0
    
    feedback_count = sum(1 for s in sessions_list if s.feedback)
    avg_rating = 0.0
    if feedback_count > 0:
        avg_rating = sum(
            s.feedback.rating for s in sessions_list if s.feedback
        ) / feedback_count
    
    return {
        "total_sessions": total_sessions,
        "resolved_sessions": resolved_sessions,
        "resolution_rate": resolved_sessions / total_sessions if total_sessions > 0 else 0,
        "total_queries": total_queries,
        "avg_queries_per_session": round(avg_queries_per_session, 2),
        "feedback_count": feedback_count,
        "average_rating": round(avg_rating, 2),
        "active_sessions": sum(1 for s in sessions_list if not s.ended_at)
    }

