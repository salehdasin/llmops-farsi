"""Main FastAPI application for LLMOps Farsi Collector API"""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core.config import settings
from .core.database import engine, Base
from .routes import logs, metrics

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info("Starting LLMOps Farsi Collector API...")
    logger.info(f"Database URL: {settings.database_url.split('@')[-1]}")  # Hide credentials

    # Create tables (in production, use Alembic migrations instead)
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created/verified")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down LLMOps Farsi Collector API...")


# Create FastAPI app
app = FastAPI(
    title="LLMOps Farsi Collector API",
    description="API for collecting and analyzing LLM interaction logs",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(logs.router)
app.include_router(metrics.router)


@app.get("/")
async def root() -> JSONResponse:
    """Root endpoint - health check"""
    return JSONResponse(
        {
            "service": "LLMOps Farsi Collector API",
            "version": "1.0.0",
            "status": "healthy",
            "endpoints": {
                "docs": "/docs",
                "logs": "/v1/logs",
                "metrics": "/v1/metrics",
            },
        }
    )


@app.get("/health")
async def health_check() -> JSONResponse:
    """Health check endpoint"""
    return JSONResponse({"status": "healthy"})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower(),
    )
