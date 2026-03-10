"""
File handling utilities for video upload and management.
Provides validation, extraction, and cleanup functions.
"""

import os
import uuid
import subprocess
from pathlib import Path
from typing import Tuple, Optional
from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import FileUploadException



def ensure_upload_directory_exists():
    """Create upload directory if it doesn't exist."""
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Upload directory ensured: {upload_dir}")


def validate_video_file(filename: str, file_size: int) -> Tuple[bool, str]:
    """
    Validate video file format and size.
    
    Args:
        filename: Original filename
        file_size: File size in bytes
        
    Returns:
        Tuple of (is_valid: bool, error_message: str)
    """
    # Check file extension
    ext = Path(filename).suffix.lower().lstrip('.')
    allowed_formats = settings.allowed_formats_list
    
    if ext not in allowed_formats:
        return False, f"Unsupported format: .{ext}. Allowed: {', '.join(allowed_formats)}"
    
    # Check file size
    min_size = 100 * 1024  # 100 KB minimum
    max_size = settings.max_upload_size_bytes
    
    if file_size < min_size:
        return False, f"File too small. Minimum size: 100 KB"
    
    if file_size > max_size:
        return False, f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE_MB} MB"
    
    return True, ""

def generate_unique_filename(original_filename: str, user_id: int) -> str:
    """
    Generate a unique, sanitized filename namespaced by user.

    NOTE: Parameter order is (original_filename, user_id) to match tests.
    """
    name = Path(original_filename).stem
    ext = Path(original_filename).suffix
    safe_name = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in name)
    unique_id = uuid.uuid4().hex[:8]
    return f"user_{user_id}_{safe_name}_{unique_id}{ext}"

def get_file_path(filename: str) -> Path:
    """
    Get full file path for a given filename.
    
    Args:
        filename: Filename
        
    Returns:
        Full Path object
    """
    return Path(settings.UPLOAD_DIR) / filename


def delete_video_file(filename: str) -> bool:
    """
    Delete a video file.
    
    Args:
        filename: Filename to delete
        
    Returns:
        True if successful, False otherwise
    """
    try:
        file_path = get_file_path(filename)
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted video file: {filename}")
            return True
        return False
    except Exception as e:
        logger.error(f"Error deleting file {filename}: {e}")
        return False


def get_video_duration(file_path: str) -> Optional[float]:
    """
    Get video duration using ffprobe.
    
    Args:
        file_path: Path to video file
        
    Returns:
        Duration in seconds or None if error
    """
    try:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1:noprint_wrappers=1",
            file_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            duration = float(result.stdout.strip())
            logger.info(f"Video duration for {file_path}: {duration}s")
            return duration
        else:
            logger.warning(f"Could not determine duration for {file_path}")
            return None
    except Exception as e:
        logger.error(f"Error getting video duration: {e}")
        return None


def extract_audio(video_path: str, audio_path: str) -> bool:
    """
    Extract audio from video file using ffmpeg.
    
    Args:
        video_path: Path to video file
        audio_path: Path for output audio file
        
    Returns:
        True if successful, False otherwise
    """
    try:
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-q:a", "9",
            "-n",  # Don't overwrite existing files
            audio_path,
            "-loglevel", "error"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            logger.info(f"Audio extracted successfully: {audio_path}")
            return True
        else:
            logger.error(f"FFmpeg error: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        logger.error(f"Audio extraction timeout for {video_path}")
        return False
    except Exception as e:
        logger.error(f"Error extracting audio: {e}")
        return False


def cleanup_temp_files(*file_paths: str) -> bool:
    """
    Clean up temporary files.
    
    Args:
        file_paths: Paths to files to delete
        
    Returns:
        True if all deleted, False if any failed
    """
    all_success = True
    
    for file_path in file_paths:
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                logger.debug(f"Cleaned up temp file: {file_path}")
        except Exception as e:
            logger.error(f"Error cleaning up temp file {file_path}: {e}")
            all_success = False
    
    return all_success


def validate_file_exists(file_path: str) -> bool:
    """
    Check if file exists.
    
    Args:
        file_path: Path to check
        
    Returns:
        True if file exists, False otherwise
    """
    return Path(file_path).exists()
