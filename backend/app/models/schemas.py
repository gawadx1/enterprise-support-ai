"""Pydantic models for request/response validation."""

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """Request model for the chat endpoint."""

    session_id: str = Field(..., min_length=1, description="Unique session identifier")
    message: str = Field(..., min_length=1, description="User message")

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()


class ChatResponse(BaseModel):
    """Structured response from the AI support agent."""

    category: str = Field(default="", description="Knowledge base category")
    answer: str = Field(default="", description="AI-generated answer")
    recommended_action: str = Field(default="", description="Suggested next step")
    ticket_required: bool = Field(
        default=False, description="Whether a ticket is needed"
    )
    sources: List[str] = Field(
        default_factory=list, description="Source knowledge bases"
    )


class ErrorResponse(BaseModel):
    """Standard error response."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(default=None, description="Additional error details")


class TicketRequest(BaseModel):
    """Request model for creating a support ticket."""

    issue: str = Field(..., min_length=1, description="Issue description")

    @field_validator("issue")
    @classmethod
    def issue_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Issue description cannot be empty")
        return v.strip()


class TicketResponse(BaseModel):
    """Response model for ticket creation."""

    ticket_id: str = Field(..., description="Generated ticket ID")
    status: str = Field(default="created", description="Ticket status")


class WarrantyRequest(BaseModel):
    """Request model for warranty check."""

    product_name: str = Field(..., min_length=1, description="Product name")

    @field_validator("product_name")
    @classmethod
    def product_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Product name cannot be empty")
        return v.strip()


class WarrantyResponse(BaseModel):
    """Response model for warranty information."""

    product: str = Field(..., description="Product name")
    warranty_info: str = Field(..., description="Warranty details")


class ClearSessionRequest(BaseModel):
    """Request model for clearing a chat session."""

    session_id: str = Field(..., min_length=1, description="Session ID to clear")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str = Field(default="healthy", description="Service status")
    model: str = Field(default="", description="Active LLM model")
    knowledge_bases: List[str] = Field(default_factory=list, description="Loaded KBs")
    active_sessions: int = Field(default=0, description="Current active sessions")


class AdminStatsResponse(BaseModel):
    """Response model for admin statistics."""

    total_conversations: int = Field(default=0, description="Total conversation count")
    active_sessions: int = Field(default=0, description="Current active sessions")
    sessions: List[str] = Field(default_factory=list, description="Active session IDs")
    knowledge_bases: List[str] = Field(default_factory=list, description="Loaded KBs")
