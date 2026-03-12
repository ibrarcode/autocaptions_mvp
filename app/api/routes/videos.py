"""
Video management endpoints.
Handles video upload, retrieval, listing, and deletion.
"""

from fastapi import APIRouter, UploadFile, File, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from fastapi import BackgroundTasks
from app.services.whisper_service import process_transcription
from app.db.database import get_db
from app.schemas.schemas import VideoUploadResponse, VideoMetadataResponse, VideoListResponse, ErrorResponse
from app.services.db_service import VideoService, TranscriptionService
from app.utils.file_handler import validate_video_file, generate_unique_filename, get_file_path, ensure_upload_directory_exists, delete_video_file, get_video_duration
from app.core.exceptions import FileUploadException
from app.core.logging import logger
from app.api.routes.auth import get_current_user_id

router = APIRouter(prefix="/api/v1/videos", tags=["Videos"])

# Swagger-ready security
security = HTTPBearer()


def verify_video_access(user_id: int, video_id: int, db: Session):
    video = VideoService.get_video_by_id(db, video_id, user_id)
    if not video:
        raise FileUploadException("Video not found or access denied")
    return video


# =========================================================
# Upload Video
# =========================================================
@router.post("/upload")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    user_id = get_current_user_id(credentials)
    ensure_upload_directory_exists()

    content = await file.read()
    file_size = len(content)

    unique_filename = generate_unique_filename(file.filename, user_id)
    file_path = get_file_path(unique_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    video = VideoService.create_video(
        db=db,
        user_id=user_id,
        filename=unique_filename,
        original_filename=file.filename,
        file_path=str(file_path),
        file_size=file_size,
    )

    transcription = TranscriptionService.create_transcription(db, video.id)

    background_tasks.add_task(
        process_transcription,
        transcription.id,
        str(file_path)
    )

    return VideoUploadResponse(
        video_id=video.id,
        transcription_id=transcription.id,
        filename=unique_filename,
        original_filename=file.filename,
        file_size=file_size,
    )

# =========================================================
# Get Video Metadata
# =========================================================
@router.get("/{video_id}", response_model=VideoMetadataResponse, responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def get_video(
    video_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    user_id = get_current_user_id(credentials)
    video = verify_video_access(user_id, video_id, db)
    return {
        "id": video.id,
        "filename": video.filename,
        "original_filename": video.original_filename,
        "file_size": video.file_size,
        "duration": video.duration,
        "transcription_id": video.transcription.id if video.transcription else None,
        "created_at": video.created_at
    }


# =========================================================
# List User Videos
# =========================================================
@router.get("/", response_model=list[VideoListResponse], responses={401: {"model": ErrorResponse}})
def list_videos(
    skip: int = 0,
    limit: int = 100,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    user_id = get_current_user_id(credentials)
    videos = VideoService.get_user_videos(db, user_id, skip, limit)
    return [
        {
            "id": video.id,
            "filename": video.filename,
            "original_filename": video.original_filename,
            "file_size": video.file_size,
            "duration": video.duration,
            "transcription_id": video.transcription.id if video.transcription else None,
            "created_at": video.created_at
        }
        for video in videos
    ]


# =========================================================
# Delete Video
# =========================================================
@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT, responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def delete_video(
    video_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    user_id = get_current_user_id(credentials)
    video = verify_video_access(user_id, video_id, db)
    delete_video_file(video.filename)
    VideoService.delete_video(db, video_id, user_id)
    logger.info(f"Video deleted: {video.filename} (user: {user_id})")