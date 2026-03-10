#!/usr/bin/env python
"""
Application entry point for running AutoCaptions server.
"""

import uvicorn
from app.core.config import settings
from app.core.logging import logger


def main():
    """Run the FastAPI server."""
    logger.info(f"Starting AutoCaptions server on {settings.SERVER_HOST}:{settings.SERVER_PORT}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"OpenAPI docs available at http://{settings.SERVER_HOST}:{settings.SERVER_PORT}/docs")
    
    uvicorn.run(
        "app.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=not settings.DEBUG
    )


if __name__ == "__main__":
    main()
