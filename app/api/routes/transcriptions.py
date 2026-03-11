"""
Transcription status, retrieval, and export routes.
Handles transcription monitoring, caption access, and format conversion.
"""

from fastapi import APIRouter, Depends, Header, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from io import BytesIO
import json
import tempfile
from datetime import datetime
import time

from app.db.database import get_db
from app.schemas.schemas import (
    TranscriptionStatusResponse, TranscriptionResponse,
    TranscriptionExportRequest, ErrorResponse, TranscriptionSegment
)
from app.services.db_service import TranscriptionService
from app.services.export_service import CaptionExporter
from app.services.whisper_service import transcribe_video, get_transcriber
from app.models.models import TranscriptionStatus, Video
from app.core.exceptions import AuthenticationException, ResourceNotFoundException, TranscriptionException
from app.core.logging import logger
from app.api.routes.auth import get_current_user_id

router = APIRouter(prefix="/api/v1/transcriptions", tags=["Transcriptions"])


def verify_transcription_access(
    user_id: int,
    transcription_id: int,
    db: Session
):
    """Verify user has access to transcription."""
    transcription = TranscriptionService.get_transcription_by_id(db, transcription_id)
    
    if not transcription:
        raise ResourceNotFoundException("Transcription", transcription_id)
    
    video = transcription.video
    if video.user_id != user_id:
        raise AuthenticationException("Not authorized to access this transcription")
    
    return transcription, video


@router.get(
    "/{transcription_id}/status",
    response_model=TranscriptionStatusResponse,
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse}
    }
)
def get_transcription_status(
    transcription_id: int,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Get transcription processing status.
    
    Returns:
        - status: pending, processing, completed, or failed
        - language: Detected language
        - confidence: Average confidence score
        - processing_time: Time taken (if completed)
        - error_message: Error details (if failed)
    
    Headers:
    - Authorization: Bearer <token>
    """
    if not authorization:
        raise AuthenticationException()
    
    user_id = get_current_user_id(authorization)
    transcription, video = verify_transcription_access(user_id, transcription_id, db)
    
    logger.info(f"Status check for transcription: {transcription_id}, user: {user_id}")
    
    return TranscriptionStatusResponse(
        transcription_id=transcription.id,
        status=transcription.status,
        language=transcription.language,
        confidence=transcription.confidence,
        processing_time=transcription.processing_time,
        error_message=transcription.error_message,
        created_at=transcription.created_at,
        updated_at=transcription.updated_at
    )


@router.get(
    "/{transcription_id}",
    response_model=TranscriptionResponse,
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse}
    }
)
def get_transcription(
    transcription_id: int,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Get complete transcription with all segments.
    
    Only available if transcription status is 'completed'.
    
    Returns:
        - raw_text: Full transcription
        - segments: Array of segment objects with timing
        - language: Detected language
        - confidence: Average confidence score
    
    Headers:
    - Authorization: Bearer <token>
    """
    if not authorization:
        raise AuthenticationException()
    
    user_id = get_current_user_id(authorization)
    transcription, video = verify_transcription_access(user_id, transcription_id, db)
    
    if transcription.status != TranscriptionStatus.COMPLETED:
        raise ResourceNotFoundException("Completed transcription", transcription_id)
    
    logger.info(f"Retrieved transcription: {transcription_id}, user: {user_id}")
    
    return TranscriptionResponse(
        id=transcription.id,
        video_id=transcription.video_id,
        raw_text=transcription.raw_text,
        status=transcription.status,
        segments=transcription.segments or [],
        language=transcription.language,
        confidence=transcription.confidence,
        processing_time=transcription.processing_time,
        created_at=transcription.created_at,
        updated_at=transcription.updated_at
    )


@router.post(
    "/{transcription_id}/process",
    response_model=TranscriptionResponse,
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse}
    }
)
def process_transcription(
    transcription_id: int,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Process video and generate transcription (synchronous).
    WARNING: This will block until transcription is complete.
    
    Only available for pending transcriptions.
    
    Returns:
        - Complete transcription with all segments
    
    Headers:
    - Authorization: Bearer <token>
    """
    if not authorization:
        raise AuthenticationException()
    
    user_id = get_current_user_id(authorization)
    transcription, video = verify_transcription_access(user_id, transcription_id, db)
    
    if transcription.status != TranscriptionStatus.PENDING:
        raise TranscriptionException(f"Transcription already in {transcription.status} state")
    
    try:
        # Mark as processing
        TranscriptionService.update_transcription_status(
            db, transcription_id, TranscriptionStatus.PROCESSING
        )
        
        # Start timer
        start_time = time.time()
        
        logger.info(f"Starting transcription process for video: {video.id}")
        
        # Perform transcription
        result = transcribe_video(video.file_path)
        
        if not result.get("success"):
            raise TranscriptionException(result.get("error", "Unknown error"))
        
        processing_time = time.time() - start_time
        
        # Update transcription with results
        transcription = TranscriptionService.update_transcription_result(
            db=db,
            transcription_id=transcription_id,
            raw_text=result.get("raw_text", ""),
            segments=result.get("segments", []),
            language=result.get("language"),
            confidence=result.get("confidence"),
            processing_time=processing_time
        )
        
        logger.info(f"Transcription completed: {transcription_id} in {processing_time:.2f}s")
        
        return TranscriptionResponse(
            id=transcription.id,
            video_id=transcription.video_id,
            raw_text=transcription.raw_text,
            status=transcription.status,
            segments=transcription.segments or [],
            language=transcription.language,
            confidence=transcription.confidence,
            processing_time=transcription.processing_time,
            created_at=transcription.created_at,
            updated_at=transcription.updated_at
        )
    
    except TranscriptionException:
        raise
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        TranscriptionService.mark_transcription_failed(db, transcription_id, str(e))
        raise TranscriptionException(f"Transcription failed: {e}")


@router.post(
    "/{transcription_id}/export",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse}
    }
)
def export_transcription(
    transcription_id: int,
    request: TranscriptionExportRequest,
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Export transcription in various formats.
    
    Supported formats:
    - **json**: Machine-readable JSON with metadata
    - **srt**: SubRip subtitle format
    - **vtt**: WebVTT format  
    - **txt**: Plain text
    
    Query parameters:
    - include_confidence: Include confidence scores (default: false)
    
    Returns:
        File download with appropriate content type
    
    Headers:
    - Authorization: Bearer <token>
    """
    if not authorization:
        raise AuthenticationException()
    
    user_id = get_current_user_id(authorization)
    transcription, video = verify_transcription_access(user_id, transcription_id, db)
    
    if transcription.status != TranscriptionStatus.COMPLETED:
        raise ResourceNotFoundException("Completed transcription", transcription_id)
    
    # Get segments
    segments = transcription.segments or []
    
    try:
        # Export in requested format
        export_data = CaptionExporter.export(
            segments,
            format=request.format,
            include_confidence=request.include_confidence
        )
        
        # Get file extension and MIME type
        file_ext = CaptionExporter.get_file_extension(request.format)
        mime_type = CaptionExporter.get_mime_type(request.format)
        
        # Create filename
        filename = f"video_{video.id}_captions{file_ext}"
        
        logger.info(f"Transcription exported: {transcription_id}, format: {request.format}")
        
        # Return as file download
        return FileResponse(
            content=export_data.encode("utf-8"),
            media_type=mime_type,
            filename=filename
        )
    
    except Exception as e:
        logger.error(f"Export error: {e}")
        raise TranscriptionException(f"Export failed: {e}")
    
    content_type = content_types.get(request.format, "text/plain")
    extension = extensions.get(request.format, "txt")
    filename = f"transcription_{transcription_id}.{extension}"
    
    logger.info(
        f"Exported transcription {transcription_id} "
        f"as {request.format}, user: {user_id}"
    )
    
    return StreamingResponse(
        iter([export_data]),
        media_type=content_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.post(
    "/{transcription_id}/process",
    status_code=status.HTTP_202_ACCEPTED,
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse}
    }
)
def process_transcription_sync(
    transcription_id: int,
    db: Session = Depends(get_db),
    token: str = None
):
    """
    Synchronously process transcription (blocking).
    
    WARNING: This endpoint blocks until transcription completes.
    For production, use an async task queue (Celery/RQ).
    
    This is useful for:
    - Development and testing
    - Short videos (< 5 minutes)
    - Testing the full pipeline
    
    Returns:
        Completed transcription response
    """
    user_id = get_current_user_id(token)
    transcription, video = verify_transcription_access(user_id, transcription_id, db)
    
    if transcription.status != TranscriptionStatus.PENDING.value:
        raise ResourceNotFoundException(
            "Pending transcription",
            transcription_id
        )
    
    logger.info(
        f"Starting synchronous transcription for video: {video.id}, "
        f"transcription: {transcription_id}"
    )
    
    try:
        # Mark as processing
        TranscriptionService.mark_processing(db, transcription_id)
        
        # Perform transcription
        transcriber = get_transcriber()
        result = transcriber.transcribe_video(video.file_path)
        
        # Save results
        TranscriptionService.mark_completed(db, transcription_id, result)
        
        # Retrieve and return completed transcription
        transcription = TranscriptionService.get_by_id(db, transcription_id)
        segments = transcription.segments if isinstance(transcription.segments, list) else json.loads(transcription.segments)
        
        logger.info(
            f"Transcription completed: {transcription_id}, "
            f"user: {user_id}, words: {transcription.word_count}"
        )
        
        return TranscriptionResponse(
            id=transcription.id,
            video_id=transcription.video_id,
            raw_text=transcription.raw_text,
            status=transcription.status,
            segments=[TranscriptionSegment(**s) for s in segments],
            language=transcription.language,
            word_count=transcription.word_count,
            average_confidence=transcription.average_confidence,
            processing_time=transcription.processing_time,
            created_at=transcription.created_at,
            updated_at=transcription.updated_at
        )
        
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}", exc_info=True)
        TranscriptionService.mark_failed(db, transcription_id, str(e))
        raise
