"""
API router initialization and aggregation.
"""

from app.api.routes import auth, videos, transcriptions, health

__all__ = ["auth", "videos", "transcriptions", "health"]
