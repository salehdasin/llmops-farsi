"""SQLAlchemy model for LLM logs"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Integer,
    Text,
    DateTime,
    Numeric,
    CheckConstraint,
    Index,
    Float,
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.ext.hybrid import hybrid_property

from ..core.database import Base


class LLMLog(Base):
    """Model for storing LLM interaction logs"""

    __tablename__ = "llm_logs"

    # Core Identity
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    timestamp_utc = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    # Application Context
    app_name = Column(String(100), nullable=False, index=True)
    environment = Column(
        String(20),
        nullable=False,
        index=True,
    )
    app_version = Column(String(50), nullable=True)

    # User & Session
    user_id = Column(String(255), nullable=True, index=True)
    session_id = Column(String(255), nullable=True, index=True)
    request_id = Column(String(255), nullable=True)

    # Request Details
    request_role = Column(String(20), nullable=True)
    request_content_preview = Column(Text, nullable=True)
    request_full_content = Column(Text, nullable=True)
    request_content_length = Column(Integer, nullable=True)
    request_language = Column(String(10), nullable=True)

    # Response Details
    response_content_preview = Column(Text, nullable=True)
    response_full_content = Column(Text, nullable=True)
    response_content_length = Column(Integer, nullable=True)

    # Token Usage
    input_tokens = Column(Integer, nullable=True)
    output_tokens = Column(Integer, nullable=True)
    # total_tokens is computed automatically

    # Model Information
    model_name = Column(String(100), nullable=False)
    provider_name = Column(String(100), nullable=False, index=True)
    model_version = Column(String(50), nullable=True)
    temperature = Column(Float, nullable=True)
    max_tokens = Column(Integer, nullable=True)

    # Performance Metrics
    latency_ms = Column(Integer, nullable=False)
    time_to_first_token_ms = Column(Integer, nullable=True)
    estimated_cost_usd = Column(Numeric(10, 6), nullable=True)

    # Status & Errors
    status = Column(String(20), nullable=False, index=True)
    error_type = Column(String(100), nullable=True)
    error_message = Column(Text, nullable=True)
    http_status_code = Column(Integer, nullable=True)

    # Metadata
    tags = Column(ARRAY(String), nullable=True)
    meta = Column(JSONB, nullable=True)

    # Constraints
    __table_args__ = (
        CheckConstraint(
            "environment IN ('dev', 'staging', 'production')",
            name="check_environment",
        ),
        CheckConstraint(
            "request_role IN ('user', 'system', 'assistant', 'tool', 'function')",
            name="check_request_role",
        ),
        CheckConstraint(
            "status IN ('success', 'error', 'timeout', 'cancelled', 'rate_limited')",
            name="check_status",
        ),
        # Composite indexes for common queries
        Index("idx_app_timestamp", "app_name", "timestamp_utc"),
        Index("idx_timestamp_desc", "timestamp_utc"),
        Index("idx_tags_gin", "tags", postgresql_using="gin"),
        Index("idx_meta_gin", "meta", postgresql_using="gin"),
    )

    @hybrid_property
    def total_tokens(self) -> Optional[int]:
        """Calculate total tokens (input + output)"""
        if self.input_tokens is not None and self.output_tokens is not None:
            return self.input_tokens + self.output_tokens
        elif self.input_tokens is not None:
            return self.input_tokens
        elif self.output_tokens is not None:
            return self.output_tokens
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": str(self.id),
            "timestamp_utc": self.timestamp_utc.isoformat() if self.timestamp_utc else None,
            "app_name": self.app_name,
            "environment": self.environment,
            "app_version": self.app_version,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "request_id": self.request_id,
            "request_role": self.request_role,
            "request_content_preview": self.request_content_preview,
            "request_content_length": self.request_content_length,
            "request_language": self.request_language,
            "response_content_preview": self.response_content_preview,
            "response_content_length": self.response_content_length,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "model_name": self.model_name,
            "provider_name": self.provider_name,
            "model_version": self.model_version,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "latency_ms": self.latency_ms,
            "time_to_first_token_ms": self.time_to_first_token_ms,
            "estimated_cost_usd": float(self.estimated_cost_usd)
            if self.estimated_cost_usd
            else None,
            "status": self.status,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "http_status_code": self.http_status_code,
            "tags": self.tags,
            "meta": self.meta,
        }

    def __repr__(self) -> str:
        return (
            f"<LLMLog(id={self.id}, app={self.app_name}, "
            f"model={self.model_name}, status={self.status})>"
        )
