"""API routes for metrics and analytics"""
from typing import Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_

from ..core.database import get_db
from ..core.security import verify_api_key
from ..models.llm_log import LLMLog
from ..schemas.metrics import MetricsOverview, AppMetrics, AppMetricsListResponse

router = APIRouter(prefix="/v1/metrics", tags=["metrics"])


@router.get("/overview", response_model=MetricsOverview)
async def get_metrics_overview(
    date_from: Optional[datetime] = Query(
        None, description="Start date (UTC). Defaults to 24 hours ago"
    ),
    date_to: Optional[datetime] = Query(None, description="End date (UTC). Defaults to now"),
    app_name: Optional[str] = Query(None, description="Filter by application name"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> MetricsOverview:
    """
    Get aggregated metrics overview for a time period.

    Provides:
    - Total requests, success/error counts and rates
    - Average and p95 latency
    - Total cost estimate
    - Breakdown by provider and model
    """
    # Default to last 24 hours
    if not date_from:
        date_from = datetime.utcnow() - timedelta(hours=24)
    if not date_to:
        date_to = datetime.utcnow()

    # Build base query
    query = db.query(LLMLog).filter(
        and_(LLMLog.timestamp_utc >= date_from, LLMLog.timestamp_utc <= date_to)
    )

    if app_name:
        query = query.filter(LLMLog.app_name == app_name)

    if environment:
        query = query.filter(LLMLog.environment == environment)

    # Total requests
    total_requests = query.count()

    # Success and error counts
    success_count = query.filter(LLMLog.status == "success").count()
    error_count = query.filter(LLMLog.status != "success").count()
    success_rate = (success_count / total_requests * 100) if total_requests > 0 else 0.0

    # Latency metrics
    latency_stats = query.with_entities(
        func.avg(LLMLog.latency_ms).label("avg_latency"),
        func.percentile_cont(0.95)
        .within_group(LLMLog.latency_ms)
        .label("p95_latency"),
    ).first()

    avg_latency_ms = float(latency_stats.avg_latency or 0)
    p95_latency_ms = float(latency_stats.p95_latency or 0) if latency_stats.p95_latency else None

    # Cost and token metrics
    cost_token_stats = query.with_entities(
        func.coalesce(func.sum(LLMLog.estimated_cost_usd), 0).label("total_cost"),
        func.coalesce(func.sum(LLMLog.input_tokens), 0).label("total_input_tokens"),
        func.coalesce(func.sum(LLMLog.output_tokens), 0).label("total_output_tokens"),
    ).first()

    total_cost_usd = float(cost_token_stats.total_cost or 0)
    total_input_tokens = int(cost_token_stats.total_input_tokens or 0)
    total_output_tokens = int(cost_token_stats.total_output_tokens or 0)

    # Breakdown by provider
    by_provider_raw = (
        query.with_entities(
            LLMLog.provider_name,
            func.count(LLMLog.id).label("request_count"),
            func.coalesce(func.sum(LLMLog.estimated_cost_usd), 0).label("total_cost"),
            func.coalesce(func.sum(LLMLog.input_tokens), 0).label("total_input_tokens"),
            func.coalesce(func.sum(LLMLog.output_tokens), 0).label("total_output_tokens"),
        )
        .group_by(LLMLog.provider_name)
        .order_by(func.count(LLMLog.id).desc())
        .all()
    )

    by_provider = [
        {
            "provider_name": row.provider_name,
            "request_count": row.request_count,
            "total_cost": float(row.total_cost),
            "total_input_tokens": int(row.total_input_tokens),
            "total_output_tokens": int(row.total_output_tokens),
        }
        for row in by_provider_raw
    ]

    # Breakdown by model
    by_model_raw = (
        query.with_entities(
            LLMLog.model_name,
            func.count(LLMLog.id).label("request_count"),
            func.coalesce(func.sum(LLMLog.estimated_cost_usd), 0).label("total_cost"),
            func.avg(LLMLog.latency_ms).label("avg_latency"),
        )
        .group_by(LLMLog.model_name)
        .order_by(func.count(LLMLog.id).desc())
        .all()
    )

    by_model = [
        {
            "model_name": row.model_name,
            "request_count": row.request_count,
            "total_cost": float(row.total_cost),
            "avg_latency_ms": float(row.avg_latency or 0),
        }
        for row in by_model_raw
    ]

    return MetricsOverview(
        total_requests=total_requests,
        success_count=success_count,
        error_count=error_count,
        success_rate=round(success_rate, 2),
        avg_latency_ms=round(avg_latency_ms, 2),
        p95_latency_ms=round(p95_latency_ms, 2) if p95_latency_ms else None,
        total_cost_usd=round(total_cost_usd, 6),
        total_input_tokens=total_input_tokens,
        total_output_tokens=total_output_tokens,
        by_provider=by_provider,
        by_model=by_model,
    )


@router.get("/apps", response_model=AppMetricsListResponse)
async def get_app_metrics(
    date_from: Optional[datetime] = Query(
        None, description="Start date (UTC). Defaults to 7 days ago"
    ),
    date_to: Optional[datetime] = Query(None, description="End date (UTC). Defaults to now"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> AppMetricsListResponse:
    """
    Get per-application metrics for a time period.

    Returns metrics for each app: request count, error rate, tokens, cost, latency.
    """
    # Default to last 7 days
    if not date_from:
        date_from = datetime.utcnow() - timedelta(days=7)
    if not date_to:
        date_to = datetime.utcnow()

    # Build query
    query = db.query(LLMLog).filter(
        and_(LLMLog.timestamp_utc >= date_from, LLMLog.timestamp_utc <= date_to)
    )

    if environment:
        query = query.filter(LLMLog.environment == environment)

    # Aggregate by app
    app_stats = (
        query.with_entities(
            LLMLog.app_name,
            func.count(LLMLog.id).label("total_requests"),
            func.sum(case((LLMLog.status != "success", 1), else_=0)).label("error_count"),
            func.coalesce(func.sum(LLMLog.input_tokens), 0).label("total_input_tokens"),
            func.coalesce(func.sum(LLMLog.output_tokens), 0).label("total_output_tokens"),
            func.coalesce(func.sum(LLMLog.estimated_cost_usd), 0).label("total_cost"),
            func.avg(LLMLog.latency_ms).label("avg_latency"),
        )
        .group_by(LLMLog.app_name)
        .order_by(func.count(LLMLog.id).desc())
        .all()
    )

    apps = []
    for row in app_stats:
        error_rate = (row.error_count / row.total_requests * 100) if row.total_requests > 0 else 0

        apps.append(
            AppMetrics(
                app_name=row.app_name,
                total_requests=row.total_requests,
                error_count=row.error_count,
                error_rate=round(error_rate, 2),
                total_input_tokens=int(row.total_input_tokens),
                total_output_tokens=int(row.total_output_tokens),
                total_cost_usd=round(float(row.total_cost), 6),
                avg_latency_ms=round(float(row.avg_latency or 0), 2),
            )
        )

    return AppMetricsListResponse(
        apps=apps,
        total_apps=len(apps),
    )
