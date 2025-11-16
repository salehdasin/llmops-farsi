"""Type definitions for LLMOps Farsi client"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4


class Environment(str, Enum):
    """Deployment environment"""

    DEV = "dev"
    STAGING = "staging"
    PRODUCTION = "production"


class LogStatus(str, Enum):
    """Log entry status"""

    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    RATE_LIMITED = "rate_limited"


class RequestRole(str, Enum):
    """Request role"""

    USER = "user"
    SYSTEM = "system"
    ASSISTANT = "assistant"
    TOOL = "tool"
    FUNCTION = "function"


@dataclass
class LogEntry:
    """Represents a single LLM interaction log entry"""

    # Required fields
    app_name: str
    environment: Environment
    model_name: str
    provider_name: str
    latency_ms: int
    status: LogStatus

    # Auto-generated
    id: UUID = field(default_factory=uuid4)
    timestamp_utc: datetime = field(default_factory=datetime.utcnow)

    # Optional application context
    app_version: Optional[str] = None

    # User & session
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None

    # Request details
    request_role: Optional[RequestRole] = None
    request_content_preview: Optional[str] = None
    request_full_content: Optional[str] = None
    request_content_length: Optional[int] = None
    request_language: Optional[str] = None

    # Response details
    response_content_preview: Optional[str] = None
    response_full_content: Optional[str] = None
    response_content_length: Optional[int] = None

    # Token usage
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None

    # Model parameters
    model_version: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None

    # Performance
    time_to_first_token_ms: Optional[int] = None
    estimated_cost_usd: Optional[float] = None

    # Errors
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    http_status_code: Optional[int] = None

    # Metadata
    tags: Optional[List[str]] = None
    meta: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        data: Dict[str, Any] = {
            "id": str(self.id),
            "timestamp_utc": self.timestamp_utc.isoformat(),
            "app_name": self.app_name,
            "environment": self.environment.value,
            "model_name": self.model_name,
            "provider_name": self.provider_name,
            "latency_ms": self.latency_ms,
            "status": self.status.value,
        }

        # Add optional fields if present
        if self.app_version:
            data["app_version"] = self.app_version
        if self.user_id:
            data["user_id"] = self.user_id
        if self.session_id:
            data["session_id"] = self.session_id
        if self.request_id:
            data["request_id"] = self.request_id
        if self.request_role:
            data["request_role"] = self.request_role.value
        if self.request_content_preview:
            data["request_content_preview"] = self.request_content_preview
        if self.request_full_content:
            data["request_full_content"] = self.request_full_content
        if self.request_content_length is not None:
            data["request_content_length"] = self.request_content_length
        if self.request_language:
            data["request_language"] = self.request_language
        if self.response_content_preview:
            data["response_content_preview"] = self.response_content_preview
        if self.response_full_content:
            data["response_full_content"] = self.response_full_content
        if self.response_content_length is not None:
            data["response_content_length"] = self.response_content_length
        if self.input_tokens is not None:
            data["input_tokens"] = self.input_tokens
        if self.output_tokens is not None:
            data["output_tokens"] = self.output_tokens
        if self.model_version:
            data["model_version"] = self.model_version
        if self.temperature is not None:
            data["temperature"] = self.temperature
        if self.max_tokens is not None:
            data["max_tokens"] = self.max_tokens
        if self.time_to_first_token_ms is not None:
            data["time_to_first_token_ms"] = self.time_to_first_token_ms
        if self.estimated_cost_usd is not None:
            data["estimated_cost_usd"] = self.estimated_cost_usd
        if self.error_type:
            data["error_type"] = self.error_type
        if self.error_message:
            data["error_message"] = self.error_message
        if self.http_status_code is not None:
            data["http_status_code"] = self.http_status_code
        if self.tags:
            data["tags"] = self.tags
        if self.meta:
            data["meta"] = self.meta

        return data
