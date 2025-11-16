"""Pydantic schemas for metrics endpoints"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class MetricsOverview(BaseModel):
    """Overview metrics for a time period"""

    total_requests: int = Field(..., description="Total number of requests")
    success_count: int = Field(..., description="Number of successful requests")
    error_count: int = Field(..., description="Number of failed requests")
    success_rate: float = Field(..., description="Success rate as percentage (0-100)")
    avg_latency_ms: float = Field(..., description="Average latency in milliseconds")
    p95_latency_ms: Optional[float] = Field(None, description="95th percentile latency")
    total_cost_usd: float = Field(..., description="Total estimated cost in USD")
    total_input_tokens: int = Field(..., description="Total input tokens")
    total_output_tokens: int = Field(..., description="Total output tokens")

    # Breakdown by provider
    by_provider: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Metrics broken down by provider",
    )

    # Breakdown by model
    by_model: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Metrics broken down by model",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "total_requests": 1247,
                "success_count": 1175,
                "error_count": 72,
                "success_rate": 94.2,
                "avg_latency_ms": 1450.5,
                "p95_latency_ms": 3200.0,
                "total_cost_usd": 12.34,
                "total_input_tokens": 398000,
                "total_output_tokens": 1059000,
                "by_provider": [
                    {
                        "provider_name": "openai",
                        "request_count": 1100,
                        "total_cost": 11.20,
                    },
                    {
                        "provider_name": "anthropic",
                        "request_count": 147,
                        "total_cost": 1.14,
                    },
                ],
                "by_model": [
                    {"model_name": "gpt-4-turbo", "request_count": 850, "total_cost": 10.50},
                    {"model_name": "gpt-3.5-turbo", "request_count": 250, "total_cost": 0.70},
                ],
            }
        }


class AppMetrics(BaseModel):
    """Metrics for a specific application"""

    app_name: str
    total_requests: int
    error_count: int
    error_rate: float = Field(..., description="Error rate as percentage")
    total_input_tokens: int
    total_output_tokens: int
    total_cost_usd: float
    avg_latency_ms: float

    class Config:
        json_schema_extra = {
            "example": {
                "app_name": "resume-bot",
                "total_requests": 1247,
                "error_count": 72,
                "error_rate": 5.8,
                "total_input_tokens": 398000,
                "total_output_tokens": 1059000,
                "total_cost_usd": 12.34,
                "avg_latency_ms": 1450.5,
            }
        }


class AppMetricsListResponse(BaseModel):
    """Response containing metrics for multiple apps"""

    apps: List[AppMetrics]
    total_apps: int
