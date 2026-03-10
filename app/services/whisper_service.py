"""
Whisper transcription service for audio processing.
Uses OpenAI Whisper (openai-whisper) for Windows compatibility.
"""

import os
import tempfile
from typing import Optional, Dict, List, Any
from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import TranscriptionException
from app.utils.file_handler import extract_audio, cleanup_temp_files
import whisper  # openai-whisper package


class WhisperTranscriber:
    """Wrapper for OpenAI Whisper transcription."""

    def __init__(self, model_size: str = None, device: str = None):
        """
        Initialize the transcriber.
        """
        self.model_size = model_size or settings.WHISPER_MODEL
        self.device = device or settings.WHISPER_DEVICE
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load Whisper model."""
        try:
            logger.info(f"Loading Whisper model: {self.model_size} (device: {self.device})")
            # openai-whisper uses device as a string: "cpu" or "cuda"
            self.model = whisper.load_model(self.model_size, device=self.device)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            raise TranscriptionException(f"Failed to load Whisper model: {e}")

    def transcribe(self, audio_path: str, language: Optional[str] = None) -> Dict[str, Any]:
        """Transcribe audio file."""
        try:
            logger.info(f"Starting transcription: {audio_path}")

            result = self.model.transcribe(
                audio_path,
                language=language,
                verbose=False,
                fp16=False  # disable fp16 for Windows CPU
            )

            segments = self._format_segments(result.get("segments", []))
            avg_confidence = self._calculate_avg_confidence(segments)

            return {
                "raw_text": result.get("text", ""),
                "segments": segments,
                "language": result.get("language", language),
                "confidence": avg_confidence,
                "success": True
            }

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise TranscriptionException(f"Transcription failed: {e}")

    def transcribe_video(self, video_path: str, language: Optional[str] = None) -> Dict[str, Any]:
        """Transcribe video file by extracting audio."""
        temp_audio = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                temp_audio = tmp.name

            logger.info(f"Extracting audio from video: {video_path}")
            success = extract_audio(video_path, temp_audio)
            if not success:
                raise TranscriptionException("Failed to extract audio from video")

            return self.transcribe(temp_audio, language)

        finally:
            if temp_audio:
                cleanup_temp_files(temp_audio)

    @staticmethod
    def _format_segments(raw_segments: List[Dict]) -> List[Dict[str, Any]]:
        segments = []
        for idx, segment in enumerate(raw_segments, 1):
            segments.append({
                "id": idx,
                "start": segment.get("start", 0),
                "end": segment.get("end", 0),
                "text": segment.get("text", "").strip(),
                "confidence": segment.get("confidence", None)
            })
        return segments

    @staticmethod
    def _calculate_avg_confidence(segments: List[Dict]) -> Optional[float]:
        confidences = [s.get("confidence") for s in segments if s.get("confidence") is not None]
        if not confidences:
            return None
        return sum(confidences) / len(confidences)


# Global singleton instance
_transcriber_instance: Optional[WhisperTranscriber] = None

def get_transcriber() -> WhisperTranscriber:
    global _transcriber_instance
    if _transcriber_instance is None:
        _transcriber_instance = WhisperTranscriber()
    return _transcriber_instance

def transcribe_audio(audio_path: str, language: Optional[str] = None) -> Dict[str, Any]:
    return get_transcriber().transcribe(audio_path, language)

def transcribe_video(video_path: str, language: Optional[str] = None) -> Dict[str, Any]:
    return get_transcriber().transcribe_video(video_path, language)