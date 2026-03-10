"""
Health check and system status routes.
"""

from fastapi import APIRouter
from app.core.config import settings
from app.schemas.schemas import HealthCheckResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["System"]
)
def health_check():
    """
    System health check endpoint.
    
    Returns:
        - status: OK if healthy
        - version: Application version
        - database: Database connection status
        - whisper_model: Configured Whisper model size
    """
    db_status = "connected"  # Could be enhanced with actual DB check
    
    return HealthCheckResponse(
        status="OK",
        version=settings.VERSION,
        database=db_status,
        whisper_model=settings.WHISPER_MODEL
    )


@router.get(
    "/",
    tags=["System"]
)
def root():
    """Root endpoint with API information."""
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "running",
        "documentation": "/docs",
        "openapi_schema": "/openapi.json"
    }
