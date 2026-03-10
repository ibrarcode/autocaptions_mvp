"""
Database service layer for CRUD operations.
Handles user, video, and transcription data management.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.models import User, Video, Transcription, TranscriptionStatus
from app.core.security import hash_password, verify_password
from app.core.exceptions import (
    ResourceNotFoundException,
    ResourceAlreadyExistsException,
    DatabaseException,
    AuthenticationException
)
from app.core.logging import logger


class UserService:
    """Service for user management operations."""
    
    @staticmethod
    def create_user(db: Session, username: str, email: str, password: str, first_name: str = None, last_name: str = None) -> User:
        """Create a new user."""
        # Check if user exists
        existing = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing:
            raise ResourceAlreadyExistsException("User", {"username": username, "email": email})
        
        hashed_password = hash_password(password)
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            first_name=first_name,
            last_name=last_name
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"User created: {username}")
        return user
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> User:
        """Authenticate user by email and password."""
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            raise AuthenticationException("Invalid email or password")
        
        if not verify_password(password, user.hashed_password):
            raise AuthenticationException("Invalid email or password")
        
        if not user.is_active:
            raise AuthenticationException("User account is inactive")
        
        logger.info(f"User authenticated: {email}")
        return user
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email."""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def update_user(db: Session, user_id: int, **kwargs) -> User:
        """Update user information."""
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise ResourceNotFoundException("User", user_id)
        
        for key, value in kwargs.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)
        
        db.commit()
        db.refresh(user)
        logger.info(f"User updated: {user_id}")
        return user
    
    @staticmethod
    def change_password(db: Session, user_id: int, current_password: str, new_password: str) -> bool:
        """Change user password."""
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise ResourceNotFoundException("User", user_id)
        
        if not verify_password(current_password, user.hashed_password):
            raise AuthenticationException("Current password is incorrect")
        
        user.hashed_password = hash_password(new_password)
        db.commit()
        logger.info(f"Password changed for user: {user_id}")
        return True


class VideoService:
    """Service for video management operations."""
    
    @staticmethod
    def create_video(db: Session, user_id: int, filename: str, original_filename: str, file_path: str, file_size: int) -> Video:
        """Create video record."""
        video = Video(
            user_id=user_id,
            filename=filename,
            original_filename=original_filename,
            file_path=file_path,
            file_size=file_size
        )
        
        db.add(video)
        db.commit()
        db.refresh(video)
        logger.info(f"Video created: {filename} (user: {user_id})")
        return video
    
    @staticmethod
    def get_video_by_id(db: Session, video_id: int, user_id: int = None) -> Optional[Video]:
        """Get video by ID, optionally filtered by user."""
        query = db.query(Video).filter(Video.id == video_id)
        
        if user_id:
            query = query.filter(Video.user_id == user_id)
        
        return query.first()
    
    @staticmethod
    def get_user_videos(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Video]:
        """Get all videos for a user."""
        return db.query(Video).filter(
            Video.user_id == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_video_duration(db: Session, video_id: int, duration: float) -> Video:
        """Update video duration."""
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ResourceNotFoundException("Video", video_id)
        
        video.duration = duration
        db.commit()
        db.refresh(video)
        return video
    
    @staticmethod
    def delete_video(db: Session, video_id: int, user_id: int = None) -> bool:
        """Delete video record."""
        query = db.query(Video).filter(Video.id == video_id)
        
        if user_id:
            query = query.filter(Video.user_id == user_id)
        
        video = query.first()
        if not video:
            raise ResourceNotFoundException("Video", video_id)
        
        filename = video.filename
        db.delete(video)
        db.commit()
        logger.info(f"Video deleted: {filename}")
        return True


class TranscriptionService:
    """Service for transcription management operations."""
    
    @staticmethod
    def create_transcription(db: Session, video_id: int) -> Transcription:
        """Create transcription record."""
        transcription = Transcription(
            video_id=video_id,
            status=TranscriptionStatus.PENDING
        )
        
        db.add(transcription)
        db.commit()
        db.refresh(transcription)
        logger.info(f"Transcription created: {transcription.id} (video: {video_id})")
        return transcription
    
    @staticmethod
    def get_transcription_by_id(db: Session, transcription_id: int) -> Optional[Transcription]:
        """Get transcription by ID."""
        return db.query(Transcription).filter(
            Transcription.id == transcription_id
        ).first()
    
    @staticmethod
    def get_transcription_by_video(db: Session, video_id: int) -> Optional[Transcription]:
        """Get transcription for a video."""
        return db.query(Transcription).filter(
            Transcription.video_id == video_id
        ).first()
    
    @staticmethod
    def update_transcription_status(db: Session, transcription_id: int, status: TranscriptionStatus) -> Transcription:
        """Update transcription processing status."""
        transcription = TranscriptionService.get_transcription_by_id(db, transcription_id)
        if not transcription:
            raise ResourceNotFoundException("Transcription", transcription_id)
        
        transcription.status = status
        db.commit()
        db.refresh(transcription)
        return transcription
    
    @staticmethod
    def update_transcription_result(
        db: Session,
        transcription_id: int,
        raw_text: str,
        segments: list,
        language: str = None,
        confidence: float = None,
        processing_time: float = None
    ) -> Transcription:
        """Update transcription with processing results."""
        transcription = TranscriptionService.get_transcription_by_id(db, transcription_id)
        if not transcription:
            raise ResourceNotFoundException("Transcription", transcription_id)
        
        transcription.raw_text = raw_text
        transcription.segments = segments
        transcription.language = language
        transcription.confidence = confidence
        transcription.processing_time = processing_time
        transcription.status = TranscriptionStatus.COMPLETED
        
        db.commit()
        db.refresh(transcription)
        return transcription
    
    @staticmethod
    def mark_transcription_failed(db: Session, transcription_id: int, error_message: str) -> Transcription:
        """Mark transcription as failed."""
        transcription = TranscriptionService.get_transcription_by_id(db, transcription_id)
        if not transcription:
            raise ResourceNotFoundException("Transcription", transcription_id)
        
        transcription.status = TranscriptionStatus.FAILED
        transcription.error_message = error_message
        
        db.commit()
        db.refresh(transcription)
        logger.error(f"Transcription failed: {transcription_id} - {error_message}")
        return transcription
