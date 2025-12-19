"""Main troubleshooting assistant class."""

import uuid
from datetime import datetime
from typing import Dict, Optional, List
import logging

from fieldsense.core.rag import RAGEngine
from fieldsense.core.models import (
    TechnicianQuery,
    AIResponse,
    TroubleshootingSession,
    RetrievedDocument
)

logger = logging.getLogger(__name__)


class TroubleshootingAssistant:
    """Main assistant class for troubleshooting queries."""
    
    def __init__(
        self,
        rag_engine: RAGEngine,
        session_storage: Optional[Dict[str, TroubleshootingSession]] = None
    ):
        """
        Initialize troubleshooting assistant.
        
        Args:
            rag_engine: RAG engine instance
            session_storage: Optional session storage (defaults to in-memory dict)
        """
        self.rag_engine = rag_engine
        self.sessions = session_storage or {}
    
    async def process_query(
        self,
        query: TechnicianQuery,
        temperature: float = 0.7,
        max_tokens: int = 1024
    ) -> AIResponse:
        """
        Process a technician query and return AI response.
        
        Args:
            query: Technician query
            temperature: LLM temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            AI response with guidance
        """
        # Generate or use existing session ID
        session_id = query.session_id or str(uuid.uuid4())
        
        logger.info(f"Processing query for session {session_id}")
        
        # Extract context from turbine context if available
        context = None
        if query.turbine_context:
            context = {
                "turbine_model": query.turbine_context.turbine_model,
                "error_codes": query.turbine_context.error_codes,
                "current_status": query.turbine_context.current_status,
                "location": query.turbine_context.location
            }
        
        # Process query with RAG
        response_text, retrieved_docs = await self.rag_engine.query(
            query_text=query.query_text,
            context=context,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Extract structured information from response
        safety_warnings = self._extract_safety_warnings(response_text)
        suggested_actions = self._extract_suggested_actions(response_text)
        requires_expert = self._detect_expert_required(response_text)
        confidence_score = self._calculate_confidence_score(retrieved_docs, requires_expert)
        
        # Create response
        ai_response = AIResponse(
            response_text=response_text,
            session_id=session_id,
            confidence_score=confidence_score,
            retrieved_documents=retrieved_docs,
            suggested_actions=suggested_actions[:5] if suggested_actions else None,
            safety_warnings=safety_warnings if safety_warnings else None,
            requires_expert=requires_expert
        )
        
        # Store in session
        if session_id not in self.sessions:
            self.sessions[session_id] = TroubleshootingSession(
                session_id=session_id,
                technician_id=query.technician_id or "unknown",
                turbine_context=query.turbine_context,
                queries=[],
                responses=[]
            )
        
        self.sessions[session_id].queries.append(query)
        self.sessions[session_id].responses.append(ai_response)
        
        logger.info(f"Query processed successfully for session {session_id}")
        return ai_response
    
    def get_session(self, session_id: str) -> Optional[TroubleshootingSession]:
        """Get a troubleshooting session by ID."""
        return self.sessions.get(session_id)
    
    def list_sessions(self, technician_id: Optional[str] = None) -> List[TroubleshootingSession]:
        """List all sessions, optionally filtered by technician."""
        if technician_id:
            return [
                session for session in self.sessions.values()
                if session.technician_id == technician_id
            ]
        return list(self.sessions.values())
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session. Returns True if deleted, False if not found."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def _extract_safety_warnings(self, text: str) -> List[str]:
        """Extract safety warnings from response text."""
        warnings = []
        if any(keyword in text.lower() for keyword in ["warning", "danger", "caution", "safety"]):
            warnings = [
                "Always follow lockout/tagout procedures",
                "Verify zero energy state before work",
                "Use appropriate PPE"
            ]
        return warnings
    
    def _extract_suggested_actions(self, text: str) -> List[str]:
        """Extract suggested actions from response text."""
        actions = []
        lines = text.split('\n')
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•')):
                actions.append(stripped)
        return actions
    
    def _detect_expert_required(self, text: str) -> bool:
        """Detect if expert consultation is needed."""
        return any(
            phrase in text.lower()
            for phrase in ["consult", "expert", "specialist", "uncertain", "not confident"]
        )
    
    def _calculate_confidence_score(
        self,
        retrieved_docs: List[RetrievedDocument],
        requires_expert: bool
    ) -> float:
        """Calculate confidence score based on retrieved documents and expert flag."""
        base_score = 0.75 if len(retrieved_docs) >= 3 else 0.60
        if requires_expert:
            base_score = min(base_score, 0.65)
        return base_score

