#!/bin/bash
# AutoCaptions API Testing Examples
# Copy-paste these curl commands to test the API

# ========================
# Setup
# ========================

# Start the server first
# python run.py

# Set variables
TOKEN=""
VIDEO_ID=""
TRANSCRIPTION_ID=""

# ========================
# 1. Health Check
# ========================

echo "1. Health Check"
curl -s http://localhost:8000/health | jq .
echo ""

# ========================
# 2. Authentication
# ========================

echo "2. Register User"
curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePassword123",
    "first_name": "John",
    "last_name": "Doe"
  }' | jq .
echo ""

echo "3. Login"
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePassword123"
  }')

echo "$LOGIN_RESPONSE" | jq .

# Extract token for subsequent requests
TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')
echo "Extracted token: ${TOKEN:0:50}..."
echo ""

echo "4. Get Current User"
curl -s -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" | jq .
echo ""

# ========================
# 3. Video Operations
# ========================

echo "5. Create Dummy Video File"
dd if=/dev/zero bs=1M count=1 of=test_video.mp4 2>/dev/null
echo "Created test_video.mp4 (1MB dummy file)"
echo ""

echo "6. Upload Video"
UPLOAD_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/videos/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@test_video.mp4")

echo "$UPLOAD_RESPONSE" | jq .

# Extract IDs
VIDEO_ID=$(echo "$UPLOAD_RESPONSE" | jq -r '.video_id')
TRANSCRIPTION_ID=$(echo "$UPLOAD_RESPONSE" | jq -r '.transcription_id')
echo "Video ID: $VIDEO_ID, Transcription ID: $TRANSCRIPTION_ID"
echo ""

echo "7. List Videos"
curl -s -X GET "http://localhost:8000/api/v1/videos" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

echo "8. Get Video Metadata"
curl -s -X GET "http://localhost:8000/api/v1/videos/$VIDEO_ID" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

# ========================
# 4. Transcription Operations
# ========================

echo "9. Check Transcription Status"
curl -s -X GET "http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/status" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

echo "10. Process Transcription (Synchronous)"
echo "Note: This will take time depending on video length and system resources"
echo "It requires Whisper model download on first run (~1-3 GB)"
# Uncomment to run (may take several minutes):
# curl -s -X POST "http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/process" \
#   -H "Authorization: Bearer $TOKEN" | jq .
echo ""

# ========================
# 5. Transcription Export (after processing)
# ========================

# These will only work after successful transcription processing

echo "11. Export Captions as JSON"
# curl -s -X POST "http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/export" \
#   -H "Authorization: Bearer $TOKEN" \
#   -H "Content-Type: application/json" \
#   -d '{"format":"json","include_timestamps":true}' | jq .
echo ""

echo "12. Export Captions as SRT"
# curl -s -X POST "http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/export" \
#   -H "Authorization: Bearer $TOKEN" \
#   -H "Content-Type: application/json" \
#   -d '{"format":"srt","include_timestamps":true}' \
#   > captions.srt
echo "# Downloaded to captions.srt"
echo ""

# ========================
# 6. Cleanup
# ========================

echo "13. Delete Video"
curl -s -X DELETE "http://localhost:8000/api/v1/videos/$VIDEO_ID" \
  -H "Authorization: Bearer $TOKEN" | jq .
echo ""

echo "14. Cleanup Test File"
rm -f test_video.mp4
echo "Removed test_video.mp4"
echo ""

echo "✓ All tests completed!"
