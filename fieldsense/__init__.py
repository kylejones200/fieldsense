"""
FieldSense - AI-Powered Field Technician Assistant Library

A library for building AI-powered troubleshooting assistants using RAG (Retrieval-Augmented Generation).
"""

__version__ = "1.0.0"

from fieldsense.core.models import (
    TechnicianQuery,
    AIResponse,
    FeedbackRequest,
    TroubleshootingSession,
    RetrievedDocument,
    TurbineContext,
    QueryType,
    IssueSeverity,
)

from fieldsense.core.rag import RAGEngine
from fieldsense.core.assistant import TroubleshootingAssistant

__all__ = [
    "RAGEngine",
    "TroubleshootingAssistant",
    "TechnicianQuery",
    "AIResponse",
    "FeedbackRequest",
    "TroubleshootingSession",
    "RetrievedDocument",
    "TurbineContext",
    "QueryType",
    "IssueSeverity",
]

