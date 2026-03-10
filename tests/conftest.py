"""
Pytest configuration and fixtures.
"""

import pytest
import tempfile
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.core.config import settings


@pytest.fixture(scope="session")
def test_db():
    """Create a test database."""
    # Use in-memory SQLite for tests
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    yield SessionLocal
    
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def temp_upload_dir(monkeypatch):
    """Create a temporary upload directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        monkeypatch.setattr(settings, "UPLOAD_DIR", temp_dir)
        yield Path(temp_dir)


@pytest.fixture
def sample_video_file(temp_upload_dir):
    """Create a sample video file for testing."""
    video_path = temp_upload_dir / "sample_video.mp4"
    # Create a minimal valid MP4 file (just for testing, not functional)
    video_path.write_bytes(b"sample video content")
    return video_path
