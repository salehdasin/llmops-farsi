"""API routes for log ingestion and querying"""
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from ..core.database import get_db
from ..core.security import verify_api_key
from ..models.llm_log import LLMLog
from ..schemas.log import (
    LLMLogCreate,
    LLMLogBatchCreate,
    LLMLogResponse,
    LogsListResponse,
    BatchCreateResponse,
)

router = APIRouter(prefix="/v1/logs", tags=["logs"])


@router.post("", response_model=BatchCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_logs(
    batch: LLMLogBatchCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> BatchCreateResponse:
    """
    Create one or more LLM log entries.

    Accepts a batch of log entries and stores them in the database.
    """
    created_logs: List[LLMLog] = []

    try:
        for log_data in batch.logs:
            # Create SQLAlchemy model from Pydantic schema
            log = LLMLog(
                id=log_data.id,
                timestamp_utc=log_data.timestamp_utc,
                app_name=log_data.app_name,
                environment=log_data.environment.value,
                app_version=log_data.app_version,
                user_id=log_data.user_id,
                session_id=log_data.session_id,
                request_id=log_data.request_id,
                request_role=log_data.request_role.value if log_data.request_role else None,
                request_content_preview=log_data.request_content_preview,
                request_full_content=log_data.request_full_content,
                request_content_length=log_data.request_content_length,
                request_language=log_data.request_language,
                response_content_preview=log_data.response_content_preview,
                response_full_content=log_data.response_full_content,
                response_content_length=log_data.response_content_length,
                input_tokens=log_data.input_tokens,
                output_tokens=log_data.output_tokens,
                model_name=log_data.model_name,
                provider_name=log_data.provider_name,
                model_version=log_data.model_version,
                temperature=log_data.temperature,
                max_tokens=log_data.max_tokens,
                latency_ms=log_data.latency_ms,
                time_to_first_token_ms=log_data.time_to_first_token_ms,
                estimated_cost_usd=log_data.estimated_cost_usd,
                status=log_data.status.value,
                error_type=log_data.error_type,
                error_message=log_data.error_message,
                http_status_code=log_data.http_status_code,
                tags=log_data.tags,
                meta=log_data.meta,
            )
            db.add(log)
            created_logs.append(log)

        db.commit()

        return BatchCreateResponse(
            created=len(created_logs),
            ids=[log.id for log in created_logs],
            message=f"Successfully created {len(created_logs)} log entries",
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create logs: {str(e)}",
        )


@router.get("", response_model=LogsListResponse)
async def list_logs(
    app_name: Optional[str] = Query(None, description="Filter by application name"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    provider_name: Optional[str] = Query(None, description="Filter by provider"),
    tag: Optional[str] = Query(None, description="Filter by tag (must contain)"),
    date_from: Optional[datetime] = Query(None, description="Filter by start date (UTC)"),
    date_to: Optional[datetime] = Query(None, description="Filter by end date (UTC)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=500, description="Items per page"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> LogsListResponse:
    """
    List LLM logs with filtering and pagination.

    Returns log previews (not full content) to avoid PII exposure.
    """
    # Build query
    query = db.query(LLMLog)

    # Apply filters
    if app_name:
        query = query.filter(LLMLog.app_name == app_name)

    if environment:
        query = query.filter(LLMLog.environment == environment)

    if status_filter:
        query = query.filter(LLMLog.status == status_filter)

    if provider_name:
        query = query.filter(LLMLog.provider_name == provider_name)

    if tag:
        query = query.filter(LLMLog.tags.contains([tag]))

    if date_from:
        query = query.filter(LLMLog.timestamp_utc >= date_from)

    if date_to:
        query = query.filter(LLMLog.timestamp_utc <= date_to)

    # Get total count
    total = query.count()

    # Apply pagination and ordering
    logs = (
        query.order_by(desc(LLMLog.timestamp_utc))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    # Calculate total pages
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return LogsListResponse(
        logs=[LLMLogResponse.model_validate(log) for log in logs],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{log_id}", response_model=LLMLogResponse)
async def get_log(
    log_id: UUID,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> LLMLogResponse:
    """
    Get a specific log entry by ID.
    """
    log = db.query(LLMLog).filter(LLMLog.id == log_id).first()

    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Log entry with ID {log_id} not found",
        )

    return LLMLogResponse.model_validate(log)
