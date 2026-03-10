"""
Unit tests for file handling utilities.
"""

import pytest
import tempfile
from pathlib import Path
from app.utils.file_handler import (
    validate_video_file, generate_unique_filename, get_file_path
)
from app.core.exceptions import FileUploadException


class TestVideoFileValidation:
    """Test video file validation."""
    
    def test_valid_video_format(self):
        """Test validation of valid video formats."""
        for fmt in ["video.mp4", "video.mov", "video.webm"]:
            is_valid, error_msg = validate_video_file(fmt, 10 * 1024 * 1024)
            assert is_valid is True
            assert error_msg == ""
    
    def test_invalid_video_format(self):
        """Test rejection of invalid formats."""
        is_valid, error_msg = validate_video_file("video.exe", 10 * 1024 * 1024)
        assert is_valid is False
        assert "Unsupported format" in error_msg
    
    def test_file_too_large(self):
        """Test rejection of files exceeding size limit."""
        from app.core.config import settings
        file_size = settings.max_upload_size_bytes + 1
        
        is_valid, error_msg = validate_video_file("video.mp4", file_size)
        assert is_valid is False
        assert "File too large" in error_msg
    
    def test_file_too_small(self):
        """Test rejection of files below minimum size."""
        is_valid, error_msg = validate_video_file("video.mp4", 50 * 1024)
        assert is_valid is False
        assert "File too small" in error_msg


class TestFilenameGeneration:
    """Test unique filename generation."""
    
    def test_generate_unique_filename(self):
        """Test filename generation."""
        user_id = 1
        original = "my_video.mp4"
        
        filename = generate_unique_filename(original, user_id)
        
        assert filename.startswith("user_1_")
        assert "my_video" in filename
        assert filename.endswith(".mp4")  # updated for new behavior
    
    def test_filename_uniqueness(self):
        """Test that repeated calls generate different filenames."""
        user_id = 1
        original = "video.mp4"
        
        filename1 = generate_unique_filename(original, user_id)
        filename2 = generate_unique_filename(original, user_id)
        
        assert filename1 != filename2
    
    def test_filename_sanitization(self):
        """Test that special characters are sanitized."""
        user_id = 1
        original = "my video!@#$%.mp4"
        
        filename = generate_unique_filename(original, user_id)
        
        # Should contain sanitized version
        assert "user_1_" in filename
        # Special chars should be removed or replaced
        assert "!@#$%" not in filename
        assert filename.endswith(".mp4")  # optional, make sure extension is still included
