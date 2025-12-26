"""
Schemas for chat API endpoints
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from enum import Enum


class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    OLLAMA = "ollama"
    GROQ = "groq"


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    session_id: Optional[str] = Field(None, description="Session identifier")
    force_low_temp: bool = Field(False, description="Force temperature=0.0 for action outputs")
    provider: Optional[Provider] = Field(None, description="Preferred provider")
    max_tokens: int = Field(1000, description="Maximum tokens in response")


class Action(BaseModel):
    type: str = Field(..., description="Action type (create_lead, create_quote, etc.)")
    data: Dict[str, Any] = Field(..., description="Action parameters")


class ChatResponse(BaseModel):
    response: str = Field(..., description="AI response text")
    actions: List[Action] = Field(default_factory=list, description="Extracted actions")
    session_id: Optional[str] = Field(None, description="Session identifier")
    diagnostics: Dict[str, Any] = Field(default_factory=dict, description="Debug information")
    model_used: Optional[str] = Field(None, description="Model that was used")
    rag_context: Optional[Dict[str, Any]] = Field(None, description="RAG context used")


class HealthResponse(BaseModel):
    status: str
    version: str
    providers_available: List[str]


class ParseActionsRequest(BaseModel):
    text: str = Field(..., description="Text to parse for actions")


class ParseActionsResponse(BaseModel):
    actions: List[Action] = Field(default_factory=list, description="Parsed actions")
