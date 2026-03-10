"""
Configuration management using environment variables.
Uses python-dotenv to load from .env file.
"""

from typing import List
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field
import os
from dotenv import load_dotenv

# Load environment variables from .env file
# This supports both relative and absolute paths
env_file = Path(__file__).parent.parent.parent / ".env"
if env_file.exists():
    load_dotenv(env_file)
else:
    # Try parent directory
    env_file_alt = Path(__file__).parent.parent / ".env"
    if env_file_alt.exists():
        load_dotenv(env_file_alt)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # =====================================================================
    # Application Settings
    # =====================================================================
    PROJECT_NAME: str = Field(default="AutoCaptions MVP", alias="PROJECT_NAME")
    VERSION: str = Field(default="1.0.0", alias="VERSION")
    DEBUG: bool = Field(default=True, alias="DEBUG")
    SERVER_HOST: str = Field(default="0.0.0.0", alias="SERVER_HOST")
    SERVER_PORT: int = Field(default=8000, alias="SERVER_PORT")
    LOG_LEVEL: str = Field(default="INFO", alias="LOG_LEVEL")
    
    # =====================================================================
    # Security
    # =====================================================================
    SECRET_KEY: str = Field(
        default="dev-secret-key-change-in-production-minimum-32-chars",
        alias="SECRET_KEY"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, alias="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # =====================================================================
    # Database
    # =====================================================================
    DATABASE_URL: str = Field(
        default="sqlite:///./autocaptions.db",
        alias="DATABASE_URL"
    )
    
    # =====================================================================
    # Whisper Configuration
    # =====================================================================
    WHISPER_MODEL: str = Field(default="base", alias="WHISPER_MODEL")
    WHISPER_DEVICE: str = Field(default="cpu", alias="WHISPER_DEVICE")
    
    # =====================================================================
    # File Upload Settings
    # =====================================================================
    UPLOAD_DIR: str = Field(default="./uploads", alias="UPLOAD_DIR")
    MAX_UPLOAD_SIZE_MB: int = Field(default=500, alias="MAX_UPLOAD_SIZE_MB")
    ALLOWED_VIDEO_FORMATS: str = Field(
        default="mp4,mov,webm,avi,mkv",
        alias="ALLOWED_VIDEO_FORMATS"
    )
    
    # =====================================================================
    # CORS Settings
    # =====================================================================
    CORS_ORIGINS: str = Field(
        default="http://localhost:3000,http://localhost:8000",
        alias="CORS_ORIGINS"
    )
    
    # =====================================================================
    # Redis Settings (Optional)
    # =====================================================================
    REDIS_URL: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    
    class Config:
        """Pydantic configuration."""
        env_file = str(env_file) if env_file.exists() else None
        case_sensitive = True
        extra = "allow"
    
    @property
    def max_upload_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    
    @property
    def allowed_formats_list(self) -> List[str]:
        """Parse allowed formats into list."""
        return [fmt.strip().lower() for fmt in self.ALLOWED_VIDEO_FORMATS.split(",")]
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    @property
    def is_sqlite(self) -> bool:
        """Check if using SQLite."""
        return "sqlite" in self.DATABASE_URL
    
    @property
    def is_postgresql(self) -> bool:
        """Check if using PostgreSQL."""
        return "postgresql" in self.DATABASE_URL


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Create a cached instance for use throughout the application
settings = get_settings()
