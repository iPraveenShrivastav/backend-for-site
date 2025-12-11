"""
Pydantic models for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class UploadResponse(BaseModel):
    """Response model for document upload."""
    message: str
    filename: str
    chunks_created: int
    total_chunks: int
    status: str


class Citation(BaseModel):
    """Citation model for source references."""
    source: str
    chunk_id: str
    text_excerpt: str
    similarity_score: float


class ChatMessage(BaseModel):
    """Chat message model."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    query: str = Field(..., min_length=1, max_length=1000, description="User question")
    chat_history: Optional[List[ChatMessage]] = Field(default=[], description="Previous chat messages")


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    answer: str
    citations: List[Citation]
    num_sources: int
    query: str
    message: Optional[str] = "success"


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    message: str
    vector_store_stats: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None


class SignupRequest(BaseModel):
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


