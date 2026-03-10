"""
API routes module initialization.
"""

from app.api.routes import auth, videos, transcriptions, health

__all__ = ["auth", "videos", "transcriptions", "health"]
