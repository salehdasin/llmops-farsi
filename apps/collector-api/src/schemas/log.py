"""Pydantic schemas for LLM log API requests/responses"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class Environment(str, Enum):
    """Environment enum"""

    DEV = "dev"
    STAGING = "staging"
    PRODUCTION = "production"


class RequestRole(str, Enum):
    """Request role enum"""

    USER = "user"
    SYSTEM = "system"
    ASSISTANT = "assistant"
    TOOL = "tool"
    FUNCTION = "function"


class LogStatus(str, Enum):
    """Log status enum"""

    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    RATE_LIMITED = "rate_limited"


class LLMLogCreate(BaseModel):
    """Schema for creating a new LLM log entry"""

    # Core Identity (auto-generated if not provided)
    id: Optional[UUID] = Field(default_factory=uuid4)
    timestamp_utc: Optional[datetime] = Field(default_factory=datetime.utcnow)

    # Application Context
    app_name: str = Field(..., max_length=100, description="Application name")
    environment: Environment = Field(..., description="Deployment environment")
    app_version: Optional[str] = Field(None, max_length=50)

    # User & Session
    user_id: Optional[str] = Field(None, max_length=255)
    session_id: Optional[str] = Field(None, max_length=255)
    request_id: Optional[str] = Field(None, max_length=255)

    # Request Details
    request_role: Optional[RequestRole] = None
    request_content_preview: Optional[str] = None
    request_full_content: Optional[str] = None
    request_content_length: Optional[int] = Field(None, ge=0)
    request_language: Optional[str] = Field(None, max_length=10)

    # Response Details
    response_content_preview: Optional[str] = None
    response_full_content: Optional[str] = None
    response_content_length: Optional[int] = Field(None, ge=0)

    # Token Usage
    input_tokens: Optional[int] = Field(None, ge=0)
    output_tokens: Optional[int] = Field(None, ge=0)

    # Model Information
    model_name: str = Field(..., max_length=100)
    provider_name: str = Field(..., max_length=100)
    model_version: Optional[str] = Field(None, max_length=50)
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1)

    # Performance Metrics
    latency_ms: int = Field(..., ge=0, description="Request latency in milliseconds")
    time_to_first_token_ms: Optional[int] = Field(None, ge=0)
    estimated_cost_usd: Optional[float] = Field(None, ge=0.0)

    # Status & Errors
    status: LogStatus = Field(..., description="Request outcome status")
    error_type: Optional[str] = Field(None, max_length=100)
    error_message: Optional[str] = None
    http_status_code: Optional[int] = Field(None, ge=100, le=599)

    # Metadata
    tags: Optional[List[str]] = None
    meta: Optional[Dict[str, Any]] = None

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        """Ensure tags are non-empty strings"""
        if v is not None:
            return [tag.strip() for tag in v if tag and tag.strip()]
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "app_name": "resume-bot",
                "environment": "production",
                "user_id": "hash:a3f5d92c",
                "session_id": "sess_abc123",
                "request_role": "user",
                "request_content_preview": "لطفاً رزومه من را بررسی کنید...",
                "request_language": "fa",
                "response_content_preview": "رزومه شما نقاط قوت خوبی دارد...",
                "input_tokens": 320,
                "output_tokens": 850,
                "model_name": "gpt-4-turbo",
                "provider_name": "openai",
                "temperature": 0.7,
                "latency_ms": 1450,
                "estimated_cost_usd": 0.00234,
                "status": "success",
                "tags": ["fa", "resume-review"],
            }
        }


class LLMLogBatchCreate(BaseModel):
    """Schema for batch creating LLM logs"""

    logs: List[LLMLogCreate] = Field(..., min_length=1, max_length=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "logs": [
                    {
                        "app_name": "test-app",
                        "environment": "dev",
                        "model_name": "gpt-3.5-turbo",
                        "provider_name": "openai",
                        "latency_ms": 500,
                        "status": "success",
                    }
                ]
            }
        }


class LLMLogResponse(BaseModel):
    """Schema for LLM log API response (excludes full content for privacy)"""

    id: UUID
    timestamp_utc: datetime
    app_name: str
    environment: str
    app_version: Optional[str]
    user_id: Optional[str]
    session_id: Optional[str]
    request_id: Optional[str]
    request_role: Optional[str]
    request_content_preview: Optional[str]
    request_content_length: Optional[int]
    request_language: Optional[str]
    response_content_preview: Optional[str]
    response_content_length: Optional[int]
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    total_tokens: Optional[int]
    model_name: str
    provider_name: str
    model_version: Optional[str]
    temperature: Optional[float]
    max_tokens: Optional[int]
    latency_ms: int
    time_to_first_token_ms: Optional[int]
    estimated_cost_usd: Optional[float]
    status: str
    error_type: Optional[str]
    error_message: Optional[str]
    http_status_code: Optional[int]
    tags: Optional[List[str]]
    meta: Optional[Dict[str, Any]]

    class Config:
        from_attributes = True


class LogsListResponse(BaseModel):
    """Response for paginated logs list"""

    logs: List[LLMLogResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BatchCreateResponse(BaseModel):
    """Response for batch create operation"""

    created: int
    ids: List[UUID]
    message: str
