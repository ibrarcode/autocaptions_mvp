from app.services.whisper_service import transcribe_video
from app.services.db_service import TranscriptionService
from app.db.database import SessionLocal
from app.core.logging import logger


def process_transcription(transcription_id: int, video_path: str):
    db = SessionLocal()

    try:
        logger.info(f"Starting transcription job: {transcription_id}")

        result = transcribe_video(video_path)

        TranscriptionService.update_transcription(
            db=db,
            transcription_id=transcription_id,
            raw_text=result["raw_text"],
            segments=result["segments"],
            language=result["language"],
            confidence=result["confidence"],
            status="COMPLETED"
        )

        logger.info(f"Transcription completed: {transcription_id}")

    except Exception as e:

        logger.error(f"Transcription failed: {e}")

        TranscriptionService.update_transcription(
            db=db,
            transcription_id=transcription_id,
            status="FAILED",
            error_message=str(e)
        )

    finally:
        db.close()