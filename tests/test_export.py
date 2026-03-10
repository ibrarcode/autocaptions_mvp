"""
Unit tests for caption export functionality.
"""

import pytest
from app.services.export_service import CaptionExporter


class TestCaptionExporter:
    """Test caption export in various formats."""
    
    @pytest.fixture
    def sample_segments(self):
        """Sample transcription segments for testing."""
        return [
            {
                "id": 0,
                "start": 0.0,
                "end": 2.5,
                "text": "Hello, this is the first segment.",
                "confidence": 0.95,
                "speaker": None
            },
            {
                "id": 1,
                "start": 2.5,
                "end": 5.0,
                "text": "This is the second segment.",
                "confidence": 0.92,
                "speaker": None
            },
            {
                "id": 2,
                "start": 5.0,
                "end": 7.5,
                "text": "And this is the third one.",
                "confidence": 0.88,
                "speaker": None
            }
        ]
    
    def test_export_srt(self, sample_segments):
        """Test SRT format export."""
        srt_output = CaptionExporter.export_srt(sample_segments)
        
        assert "1" in srt_output
        assert "00:00:00,000 --> 00:00:02,500" in srt_output
        assert "Hello, this is the first segment." in srt_output
    
    def test_export_srt_with_confidence(self, sample_segments):
        """Test SRT export with confidence scores."""
        srt_output = CaptionExporter.export_srt(sample_segments, include_confidence=True)
        
        assert "[Confidence:" in srt_output
        assert "95%" in srt_output or "0.95" in srt_output
    
    def test_export_json(self, sample_segments):
        """Test JSON format export."""
        json_output = CaptionExporter.export_json(sample_segments)
        
        assert "segments" in json_output
        assert "Hello" in json_output
        
        # Verify it's valid JSON
        import json
        data = json.loads(json_output)
        assert len(data["segments"]) == 3
    
    def test_export_txt(self, sample_segments):
        """Test plain text export."""
        txt_output = CaptionExporter.export_txt(sample_segments)
        
        assert "Hello, this is the first segment." in txt_output
        assert "[00:00 - 00:02]" in txt_output
    
    def test_export_vtt(self, sample_segments):
        """Test WebVTT format export."""
        vtt_output = CaptionExporter.export_vtt(sample_segments)
        
        assert "WEBVTT" in vtt_output
        assert "00:00:00.000 --> 00:00:02.500" in vtt_output
        assert "Hello, this is the first segment." in vtt_output
    
    def test_generic_export(self, sample_segments):
        """Test generic export function with multiple formats."""
        for fmt in ["json", "srt", "vtt", "txt"]:
            output = CaptionExporter.export(sample_segments, fmt)
            assert len(output) > 0
            
            # Each format should contain text segments
            assert "Hello" in output or "WEBVTT" in output or "segments" in output
    
    def test_empty_segments(self):
        """Test exporting empty segment list."""
        output = CaptionExporter.export([], "json")
        assert len(output) > 0
        
        import json
        data = json.loads(output)
        assert data["segments"] == []
