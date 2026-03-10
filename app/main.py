"""
Main FastAPI application factory and configuration.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.logging import logger, setup_logging
from app.core.exceptions import BaseAPIException
from app.schemas.schemas import ErrorResponse
from app.db.database import create_all_tables
from app.api.routes import auth, videos, transcriptions, health

# Initialize logging
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    logger.info(f"Whisper model: {settings.WHISPER_MODEL} on {settings.WHISPER_DEVICE}")
    
    # Create database tables
    create_all_tables()
    logger.info("Database tables initialized")
    
    yield
    
    # Shutdown
    logger.info(f"Shutting down {settings.PROJECT_NAME}")


def create_app() -> FastAPI:
    """
    FastAPI application factory.
    Creates and configures the FastAPI app instance.
    """
    
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description="Professional auto-caption generator for short-form videos",
        version=settings.VERSION,
        lifespan=lifespan
    )
    
    # ========================================================================
    # Middleware Setup
    # ========================================================================
    
    # CORS Middleware for frontend access
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["content-disposition"]
    )
    
    # GZIP compression for responses > 500 bytes
    app.add_middleware(GZipMiddleware, minimum_size=500)
    
    # ========================================================================
    # Exception Handlers
    # ========================================================================
    
    @app.exception_handler(BaseAPIException)
    async def api_exception_handler(request: Request, exc: BaseAPIException):
        """Handle custom API exceptions."""
        logger.error(
            f"API Exception: {exc.error_code} - {exc.message} "
            f"(status: {exc.status_code}, path: {request.url.path})"
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status_code": exc.status_code,
                "error_code": exc.error_code,
                "message": exc.message,
                "details": None
            }
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle Pydantic validation errors."""
        logger.warning(
            f"Validation Error at {request.url.path}: {len(exc.errors())} errors"
        )
        
        # Extract first error details
        errors = exc.errors()
        error_detail = None
        if errors:
            first_error = errors[0]
            error_detail = {
                "field": ".".join(str(x) for x in first_error.get("loc", [])),
                "type": first_error.get("type"),
                "message": first_error.get("msg")
            }
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "status_code": 422,
                "error_code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": error_detail
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle unexpected exceptions."""
        logger.error(
            f"Unexpected error: {str(exc)} (path: {request.url.path})",
            exc_info=True
        )
        
        # Don't leak internal details in production
        message = "Internal server error"
        if settings.DEBUG:
            message = str(exc)
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "error_code": "INTERNAL_ERROR",
                "message": message,
                "details": None
            }
        )
    
    # ========================================================================
    # Route Registration
    # ========================================================================
    
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(videos.router)
    app.include_router(transcriptions.router)
    
    # ========================================================================
    # Request Logging Middleware
    # ========================================================================
    
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """Log all incoming requests."""
        logger.debug(f"{request.method} {request.url.path}")
        response = await call_next(request)
        logger.debug(f"Response: {response.status_code}")
        return response
    
    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
