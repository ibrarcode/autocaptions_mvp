"""
Pydantic schemas for request/response validation.
Defines data models for API endpoints.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr, field_validator
from datetime import datetime
from app.models.models import TranscriptionStatus


# ============================================================================
# User Schemas
# ============================================================================


class UserRegisterRequest(BaseModel):
    """Request schema for user registration."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        """Ensure password meets security requirements."""
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserLoginRequest(BaseModel):
    """Request schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Response schema for user data."""
    id: int
    username: str
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserUpdateRequest(BaseModel):
    """Request schema for user profile updates."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class UserChangePasswordRequest(BaseModel):
    """Request schema for password change."""
    current_password: str
    new_password: str = Field(..., min_length=8)


# ============================================================================
# Token Schemas
# ============================================================================


class TokenResponse(BaseModel):
    """Response schema for authentication tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefreshRequest(BaseModel):
    """Request schema for token refresh."""
    refresh_token: str


# ============================================================================
# Video Schemas
# ============================================================================


class VideoUploadResponse(BaseModel):
    """Response schema for video upload."""
    video_id: int
    transcription_id: int
    filename: str
    original_filename: str
    file_size: int
    status: str = "pending"
    message: str = "Video uploaded successfully. Transcription will start shortly."


class VideoMetadataResponse(BaseModel):
    """Response schema for video metadata."""
    id: int
    filename: str
    original_filename: str
    file_size: int
    duration: Optional[float]
    transcription_id: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class VideoListResponse(BaseModel):
    """Response schema for video list."""
    id: int
    filename: str
    original_filename: str
    file_size: int
    duration: Optional[float]
    transcription_id: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Transcription Schemas
# ============================================================================


class TranscriptionSegment(BaseModel):
    """Schema for a single transcription segment."""
    id: int
    start: float
    end: float
    text: str
    confidence: Optional[float] = None
    
    class Config:
        from_attributes = True


class TranscriptionStatusResponse(BaseModel):
    """Response schema for transcription status."""
    transcription_id: int
    status: TranscriptionStatus
    language: Optional[str]
    confidence: Optional[float]
    processing_time: Optional[float]
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TranscriptionResponse(BaseModel):
    """Response schema for complete transcription."""
    id: int
    video_id: int
    raw_text: Optional[str]
    status: TranscriptionStatus
    segments: Optional[List[TranscriptionSegment]]
    language: Optional[str]
    confidence: Optional[float]
    processing_time: Optional[float]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TranscriptionExportRequest(BaseModel):
    """Request schema for caption export."""
    format: str = Field(..., pattern="^(srt|vtt|json|txt)$")
    include_confidence: bool = False


class TranscriptionExportResponse(BaseModel):
    """Response schema for export completion."""
    format: str
    status: str = "success"
    message: str


# ============================================================================
# Error Schemas
# ============================================================================


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    status_code: int
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None


class HealthCheckResponse(BaseModel):
    """Response schema for health check."""
    status: str
    version: str
    database: str
    whisper_model: str
