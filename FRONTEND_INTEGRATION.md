# Frontend Integration Guide

## JSON Response Structures for TikTok/YouTube Shorts Style Display

This document describes the JSON response structures returned by the AutoCaptions API for frontend integration.

### 1. Transcription Response (Complete)

**Endpoint:** `GET /api/v1/transcriptions/{transcription_id}`

```json
{
  "id": 15,
  "video_id": 42,
  "raw_text": "Hello there. This is a test video. The weather today is beautiful.",
  "status": "completed",
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 1.5,
      "text": "Hello there.",
      "confidence": 0.97,
      "speaker": null
    },
    {
      "id": 1,
      "start": 1.5,
      "end": 3.2,
      "text": "This is a test video.",
      "confidence": 0.94,
      "speaker": null
    },
    {
      "id": 2,
      "start": 3.2,
      "end": 5.5,
      "text": "The weather today is beautiful.",
      "confidence": 0.91,
      "speaker": null
    }
  ],
  "language": "en",
  "word_count": 45,
  "average_confidence": 0.94,
  "processing_time": 12.4,
  "created_at": "2024-01-15T10:31:00",
  "updated_at": "2024-01-15T10:31:12"
}
```

### 2. Transcription Status Response

**Endpoint:** `GET /api/v1/transcriptions/{transcription_id}/status`

```json
{
  "transcription_id": 15,
  "video_id": 42,
  "status": "processing",
  "progress": 0.6,
  "word_count": 45,
  "processing_time": 8.2,
  "error_message": null,
  "created_at": "2024-01-15T10:31:00",
  "updated_at": "2024-01-15T10:31:08"
}
```

### 3. Video Upload Response

**Endpoint:** `POST /api/v1/videos/upload`

```json
{
  "video_id": 42,
  "transcription_id": 15,
  "filename": "user_1_20240115_103000_my_video.mp4",
  "file_size": 5242880,
  "duration": 120.5,
  "status": "pending",
  "message": "Video uploaded successfully. Transcription will start shortly."
}
```

### 4. Video List Response

**Endpoint:** `GET /api/v1/videos`

```json
[
  {
    "id": 42,
    "filename": "user_1_20240115_103000_my_video.mp4",
    "original_filename": "my_video.mp4",
    "file_size": 5242880,
    "duration": 120.5,
    "format": "mp4",
    "transcription_status": "completed",
    "upload_timestamp": "2024-01-15T10:30:00"
  },
  {
    "id": 41,
    "filename": "user_1_20240115_092000_another_video.mov",
    "original_filename": "another_video.mov",
    "file_size": 3145728,
    "duration": 85.3,
    "format": "mov",
    "transcription_status": "pending",
    "upload_timestamp": "2024-01-15T09:20:00"
  }
]
```

### 5. Caption Export Response (SRT Format)

**Endpoint:** `POST /api/v1/transcriptions/{transcription_id}/export`
**Request Body:**
```json
{
  "format": "srt",
  "include_timestamps": true,
  "include_confidence": false
}
```

**Response:** (File download with content)
```
1
00:00:00,000 --> 00:00:01,500
Hello there.

2
00:00:01,500 --> 00:00:03,200
This is a test video.

3
00:00:03,200 --> 00:00:05,500
The weather today is beautiful.
```

### 6. Caption Export Response (JSON Format)

**Endpoint:** `POST /api/v1/transcriptions/{transcription_id}/export`
**Request Body:**
```json
{
  "format": "json",
  "include_timestamps": true,
  "include_confidence": true
}
```

**Response:**
```json
{
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 1.5,
      "text": "Hello there.",
      "confidence": 0.97,
      "speaker": null
    },
    {
      "id": 1,
      "start": 1.5,
      "end": 3.2,
      "text": "This is a test video.",
      "confidence": 0.94,
      "speaker": null
    }
  ],
  "format": "json",
  "exported_at": "2024-01-15T10:35:00.123456"
}
```

## Frontend Implementation Examples

### React Component - Caption Display

```javascript
import React, { useState, useEffect } from 'react';

const CaptionDisplay = ({ videoElement, transcription }) => {
  const [currentSegment, setCurrentSegment] = useState(null);

  useEffect(() => {
    const updateCaption = () => {
      if (!videoElement) return;
      
      const currentTime = videoElement.currentTime;
      const segment = transcription.segments.find(
        seg => currentTime >= seg.start && currentTime < seg.end
      );
      
      setCurrentSegment(segment);
    };

    const interval = setInterval(updateCaption, 100);
    return () => clearInterval(interval);
  }, [videoElement, transcription]);

  if (!currentSegment) return null;

  return (
    <div style={{
      position: 'absolute',
      bottom: '20px',
      left: '50%',
      transform: 'translateX(-50%)',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      color: 'white',
      padding: '10px 20px',
      borderRadius: '8px',
      textAlign: 'center',
      maxWidth: '90%',
      fontSize: '18px',
      fontWeight: 'bold'
    }}>
      <p style={{ margin: '0 0 5px 0' }}>
        {currentSegment.text}
      </p>
      <p style={{
        margin: 0,
        fontSize: '12px',
        opacity: 0.7
      }}>
        Confidence: {(currentSegment.confidence * 100).toFixed(0)}%
      </p>
    </div>
  );
};

export default CaptionDisplay;
```

### Vue Component - Caption Display

```vue
<template>
  <div v-if="currentSegment" class="caption-container">
    <p class="caption-text">{{ currentSegment.text }}</p>
    <p class="caption-confidence">
      Confidence: {{ Math.round(currentSegment.confidence * 100) }}%
    </p>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';

const props = defineProps({
  videoElement: HTMLVideoElement,
  transcription: Object
});

const currentTime = ref(0);
const updateInterval = ref(null);

const currentSegment = computed(() => {
  if (!props.transcription?.segments) return null;
  
  return props.transcription.segments.find(
    seg => currentTime.value >= seg.start && currentTime.value < seg.end
  );
});

const updateTime = () => {
  if (props.videoElement) {
    currentTime.value = props.videoElement.currentTime;
  }
};

onMounted(() => {
  if (props.videoElement) {
    props.videoElement.addEventListener('timeupdate', updateTime);
    updateInterval.value = setInterval(updateTime, 100);
  }
});

onUnmounted(() => {
  if (props.videoElement) {
    props.videoElement.removeEventListener('timeupdate', updateTime);
  }
  if (updateInterval.value) {
    clearInterval(updateInterval.value);
  }
});
</script>

<style scoped>
.caption-container {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  background-color: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 10px 20px;
  border-radius: 8px;
  text-align: center;
  max-width: 90%;
  z-index: 10;
}

.caption-text {
  margin: 0 0 5px 0;
  font-size: 18px;
  font-weight: bold;
}

.caption-confidence {
  margin: 0;
  font-size: 12px;
  opacity: 0.7;
}
</style>
```

### Status Polling Example

```javascript
async function pollTranscriptionStatus(transcriptionId, token) {
  const maxAttempts = 300; // 5 minutes with 1-second intervals
  let attempts = 0;

  while (attempts < maxAttempts) {
    const response = await fetch(
      `/api/v1/transcriptions/${transcriptionId}/status`,
      {
        headers: { Authorization: `Bearer ${token}` }
      }
    );

    const status = await response.json();

    if (status.status === 'completed') {
      return status;
    }

    if (status.status === 'failed') {
      throw new Error(`Transcription failed: ${status.error_message}`);
    }

    // Wait 1 second before polling again
    await new Promise(resolve => setTimeout(resolve, 1000));
    attempts++;
  }

  throw new Error('Transcription polling timeout');
}
```

## Authentication Headers

All protected endpoints require:
```
Authorization: Bearer {access_token}
```

Example:
```javascript
fetch('/api/v1/transcriptions/15', {
  headers: {
    'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...'
  }
})
```

## Error Handling

All endpoints return error responses in this format:

```json
{
  "status_code": 401,
  "error_code": "AUTH_ERROR",
  "message": "Invalid or expired token",
  "details": null
}
```

Common error codes:
- `AUTH_ERROR`: Authentication failures
- `FORBIDDEN`: Authorization failures
- `NOT_FOUND`: Resource not found
- `VALIDATION_ERROR`: Invalid request data
- `UPLOAD_ERROR`: File upload issues
- `TRANSCRIPTION_ERROR`: Transcription processing failed
- `CONFLICT`: Resource already exists (e.g., duplicate email)

## Performance Tips

1. **Segment-based rendering**: Update captions every 100ms using segments
2. **Lazy loading**: Fetch transcriptions only when needed
3. **Caching**: Cache transcription results in browser localStorage
4. **Status pooling**: Use exponential backoff for status checks
5. **Export format selection**: Use JSON for DOM updates, SRT/VTT for download

## WebSocket Support (Future)

The API currently uses HTTP polling. Future versions may support WebSocket for real-time transcription updates.
