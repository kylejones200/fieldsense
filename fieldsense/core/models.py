"""Data models for the First Time Right library."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class QueryType(str, Enum):
    """Type of query from technician."""
    TEXT = "text"
    VOICE = "voice"


class IssueSeverity(str, Enum):
    """Severity level of the issue."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TurbineContext(BaseModel):
    """Context about the turbine being serviced."""
    turbine_id: str
    turbine_model: Optional[str] = None
    location: Optional[str] = None
    error_codes: Optional[List[str]] = []
    current_status: Optional[str] = None
    weather_conditions: Optional[str] = None


class TechnicianQuery(BaseModel):
    """Incoming query from a technician."""
    query_text: str = Field(..., description="The technician's question or issue description")
    query_type: QueryType = QueryType.TEXT
    session_id: Optional[str] = None
    turbine_context: Optional[TurbineContext] = None
    technician_id: Optional[str] = None


class RetrievedDocument(BaseModel):
    """A document retrieved from the knowledge base."""
    content: str
    source: str
    relevance_score: float
    metadata: Optional[Dict[str, Any]] = {}


class AIResponse(BaseModel):
    """Response from the AI assistant."""
    response_text: str
    session_id: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    retrieved_documents: List[RetrievedDocument] = []
    suggested_actions: Optional[List[str]] = []
    safety_warnings: Optional[List[str]] = []
    related_videos: Optional[List[str]] = []
    requires_expert: bool = False
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class FeedbackRequest(BaseModel):
    """Feedback from technician on AI response."""
    session_id: str
    response_id: Optional[str] = None
    rating: int = Field(ge=1, le=5, description="Rating from 1-5")
    was_helpful: bool
    comments: Optional[str] = None
    issue_resolved: bool = False
    time_to_resolution_minutes: Optional[int] = None


class TroubleshootingSession(BaseModel):
    """A troubleshooting session tracking."""
    session_id: str
    technician_id: str
    turbine_context: Optional[TurbineContext] = None
    queries: List[TechnicianQuery] = []
    responses: List[AIResponse] = []
    started_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    resolved: bool = False
    feedback: Optional[FeedbackRequest] = None


class HealthCheck(BaseModel):
    """Health check response."""
    status: str
    environment: str
    llm_connected: bool
    vector_store_connected: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)

