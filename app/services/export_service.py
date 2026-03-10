"""
Caption export service for generating subtitles in various formats.
Supports SRT, VTT, JSON, and plain text formats.
"""

import json
from typing import List, Dict, Any, Optional
from datetime import timedelta
from app.core.logging import logger
from app.core.exceptions import ExportException


class CaptionExporter:
    """Service for exporting captions in multiple formats."""
    
    @staticmethod
    def format_timestamp_srt(seconds: float) -> str:
        """
        Format timestamp for SRT format (HH:MM:SS,mmm).
        
        Args:
            seconds: Time in seconds
            
        Returns:
            Formatted timestamp string
        """
        td = timedelta(seconds=seconds)
        hours = td.seconds // 3600
        minutes = (td.seconds % 3600) // 60
        secs = td.seconds % 60
        millis = td.microseconds // 1000
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    @staticmethod
    def format_timestamp_vtt(seconds: float) -> str:
        """
        Format timestamp for VTT format (HH:MM:SS.mmm).
        Same as SRT but with period instead of comma.
        """
        ts = CaptionExporter.format_timestamp_srt(seconds)
        return ts.replace(",", ".")
    
    @staticmethod
    def export_srt(segments: List[Dict[str, Any]], include_confidence: bool = False) -> str:
        """
        Export captions as SRT format.
        
        Args:
            segments: List of segment dictionaries
            include_confidence: Include confidence scores in captions
            
        Returns:
            SRT formatted string
        """
        try:
            srt_lines = []
            
            for segment in segments:
                # Sequence number
                srt_lines.append(str(segment.get("id", "")))
                
                # Timestamp
                start = CaptionExporter.format_timestamp_srt(segment.get("start", 0))
                end = CaptionExporter.format_timestamp_srt(segment.get("end", 0))
                srt_lines.append(f"{start} --> {end}")
                
                # Text with optional confidence
                text = segment.get("text", "")
                if include_confidence and segment.get("confidence"):
                    confidence = int(segment.get("confidence", 0) * 100)
                    text += f" [Confidence: {confidence}%]"
                
                srt_lines.append(text)
                srt_lines.append("")  # Blank line
            
            return "\n".join(srt_lines).strip()
        except Exception as e:
            logger.error(f"Error exporting SRT: {e}")
            raise ExportException(f"Failed to export SRT format: {e}")
    
    @staticmethod
    def export_vtt(segments: List[Dict[str, Any]], include_confidence: bool = False) -> str:
        """
        Export captions as VTT (WebVTT) format.
        
        Args:
            segments: List of segment dictionaries
            include_confidence: Include confidence scores
            
        Returns:
            VTT formatted string
        """
        try:
            vtt_lines = ["WEBVTT"]
            vtt_lines.append("")
            
            for segment in segments:
                start = CaptionExporter.format_timestamp_vtt(segment.get("start", 0))
                end = CaptionExporter.format_timestamp_vtt(segment.get("end", 0))
                vtt_lines.append(f"{start} --> {end}")

                text = segment.get("text", "")

                if include_confidence and segment.get("confidence"):
                    confidence = int(segment.get("confidence", 0) * 100)
                    text += f" [Confidence: {confidence}%]"

                vtt_lines.append(text)
                vtt_lines.append("")     

            return "\n".join(vtt_lines).strip()
        except Exception as e:
            logger.error(f"Error exporting VTT: {e}")
            raise ExportException(f"Failed to export VTT format: {e}")
    
    @staticmethod
    def export_json(segments: List[Dict[str, Any]], include_confidence: bool = True) -> str:
        """
        Export captions as JSON format.
        
        Args:
            segments: List of segment dictionaries
            include_confidence: Include confidence scores
            
        Returns:
            JSON formatted string
        """
        try:
            output = {
                "format": "captions",
                "segments": []
            }
            
            for segment in segments:
                seg_data = {
                    "id": segment.get("id"),
                    "start": segment.get("start", 0),
                    "end": segment.get("end", 0),
                    "text": segment.get("text", "")
                }
                
                if include_confidence and segment.get("confidence"):
                    seg_data["confidence"] = segment.get("confidence")
                
                output["segments"].append(seg_data)
            
            return json.dumps(output, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error exporting JSON: {e}")
            raise ExportException(f"Failed to export JSON format: {e}")
    
    @staticmethod
    def export_txt(segments: List[Dict[str, Any]], include_confidence: bool = False) -> str:
        """Export captions as plain text format with timestamps."""
        try:
            txt_lines = []

            for segment in segments:

                # ✅ define text FIRST
                text = segment.get("text", "")

                start = int(segment.get("start", 0))
                end = int(segment.get("end", 0))

                start_min, start_sec = divmod(start, 60)
                end_min, end_sec = divmod(end, 60)

                timestamp = f"[{start_min:02d}:{start_sec:02d} - {end_min:02d}:{end_sec:02d}]"

                if include_confidence and segment.get("confidence"):
                    confidence = int(segment.get("confidence", 0) * 100)
                    text += f" [{confidence}%]"

                txt_lines.append(f"{timestamp} {text}")

            return "\n".join(txt_lines)

        except Exception as e:
            logger.error(f"Error exporting TXT: {e}")
            raise ExportException(f"Failed to export TXT format: {e}")
    
    @staticmethod
    def export(
        segments: List[Dict[str, Any]],
        format: str = "srt",
        include_confidence: bool = False
    ) -> str:
        """
        Export captions in specified format.
        
        Args:
            segments: List of segment dictionaries
            format: Export format (srt, vtt, json, txt)
            include_confidence: Include confidence scores
            
        Returns:
            Formatted caption string
        """
        format = format.lower()
        
        if format == "srt":
            return CaptionExporter.export_srt(segments, include_confidence)
        elif format == "vtt":
            return CaptionExporter.export_vtt(segments, include_confidence)
        elif format == "json":
            return CaptionExporter.export_json(segments, include_confidence)
        elif format == "txt":
            return CaptionExporter.export_txt(segments, include_confidence)
        else:
            raise ExportException(f"Unsupported export format: {format}")
    
    @staticmethod
    def get_file_extension(format: str) -> str:
        """Get file extension for export format."""
        extension_map = {
            "srt": ".srt",
            "vtt": ".vtt",
            "json": ".json",
            "txt": ".txt"
        }
        return extension_map.get(format.lower(), ".txt")
    
    @staticmethod
    def get_mime_type(format: str) -> str:
        """Get MIME type for export format."""
        mimetype_map = {
            "srt": "text/plain",
            "vtt": "text/vtt",
            "json": "application/json",
            "txt": "text/plain"
        }
        return mimetype_map.get(format.lower(), "text/plain")
