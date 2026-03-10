@REM AutoCaptions API Testing Examples (Windows PowerShell)
@REM Copy-paste these commands to test the API

# Note: Use PowerShell, not CMD for better JSON support
# You can install jq for Windows from: https://stedolan.github.io/jq/download/

# ========================
# Setup
# ========================

# Start the server first: python run.py

# ========================
# 1. Health Check
# ========================

Write-Host "1. Health Check" -ForegroundColor Cyan
Invoke-WebRequest -Uri "http://localhost:8000/health" -Method GET | ConvertTo-Json | Write-Host

# ========================
# 2. Authentication
# ========================

Write-Host "`n2. Register User" -ForegroundColor Cyan
$register_body = @{
    username = "john_doe"
    email = "john@example.com"
    password = "SecurePassword123"
    first_name = "John"
    last_name = "Doe"
} | ConvertTo-Json

$register_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/auth/register" `
    -Method POST `
    -ContentType "application/json" `
    -Body $register_body

Write-Host $register_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

Write-Host "`n3. Login" -ForegroundColor Cyan
$login_body = @{
    email = "john@example.com"
    password = "SecurePassword123"
} | ConvertTo-Json

$login_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/auth/login" `
    -Method POST `
    -ContentType "application/json" `
    -Body $login_body

$login_data = $login_response.Content | ConvertFrom-Json
Write-Host $login_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

$TOKEN = $login_data.access_token
Write-Host "`nToken: $($TOKEN.Substring(0,50))..."

Write-Host "`n4. Get Current User" -ForegroundColor Cyan
$header = @{ Authorization = "Bearer $TOKEN" }
$user_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/auth/me" `
    -Method GET `
    -Headers $header `
    -ContentType "application/json"

Write-Host $user_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

# ========================
# 3. Video Operations
# ========================

Write-Host "`n5. Create Dummy Video File" -ForegroundColor Cyan
$dummyFile = "test_video.mp4"
$bytes = New-Object byte[] (1024*1024)  # 1MB file
[System.IO.File]::WriteAllBytes($dummyFile, $bytes)
Write-Host "Created test_video.mp4 (1MB dummy file)"

Write-Host "`n6. Upload Video" -ForegroundColor Cyan
$upload_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/videos/upload" `
    -Method POST `
    -Headers $header `
    -InFile $dummyFile

$upload_data = $upload_response.Content | ConvertFrom-Json
Write-Host $upload_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

$VIDEO_ID = $upload_data.video_id
$TRANSCRIPTION_ID = $upload_data.transcription_id
Write-Host "Video ID: $VIDEO_ID, Transcription ID: $TRANSCRIPTION_ID"

Write-Host "`n7. List Videos" -ForegroundColor Cyan
$list_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/videos" `
    -Method GET `
    -Headers $header

Write-Host $list_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

Write-Host "`n8. Get Video Metadata" -ForegroundColor Cyan
$video_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/videos/$VIDEO_ID" `
    -Method GET `
    -Headers $header

Write-Host $video_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

# ========================
# 4. Transcription Operations
# ========================

Write-Host "`n9. Check Transcription Status" -ForegroundColor Cyan
$status_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/status" `
    -Method GET `
    -Headers $header

Write-Host $status_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

Write-Host "`n10. Process Transcription (Synchronous)" -ForegroundColor Cyan
Write-Host "Note: This may take time depending on video length and system resources"
Write-Host "It requires Whisper model download on first run (1-3 GB)"
Write-Host "Uncomment the command below and run manually if you want to process:"
Write-Host "# Process-Transcription: $TRANSCRIPTION_ID"

# Uncomment to run (may take several minutes):
# $process_response = Invoke-WebRequest `
#     -Uri "http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/process" `
#     -Method POST `
#     -Headers $header
# Write-Host $process_response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10

# ========================
# 5. Transcription Export (after processing)
# ========================

Write-Host "`n11. Export Captions as JSON (after processing)" -ForegroundColor Cyan
Write-Host "# curl -like command:"
Write-Host "Invoke-WebRequest ``"
Write-Host "    -Uri 'http://localhost:8000/api/v1/transcriptions/$TRANSCRIPTION_ID/export' ``"
Write-Host "    -Method POST ``"
Write-Host "    -Headers @{ Authorization = 'Bearer `$TOKEN' } ``"
Write-Host "    -ContentType 'application/json' ``"
Write-Host "    -Body ('{`"format`":`"json`",`"include_timestamps`":true}' | ConvertTo-Json)"

Write-Host "`n12. Export Captions as SRT (after processing)" -ForegroundColor Cyan
Write-Host "# Downloads captions.srt"

# ========================
# 6. Cleanup
# ========================

Write-Host "`n13. Delete Video" -ForegroundColor Cyan
$delete_response = Invoke-WebRequest `
    -Uri "http://localhost:8000/api/v1/videos/$VIDEO_ID" `
    -Method DELETE `
    -Headers $header

Write-Host "Video deleted: HTTP $($delete_response.StatusCode)"

Write-Host "`n14. Cleanup Test File" -ForegroundColor Cyan
Remove-Item $dummyFile
Write-Host "Removed test_video.mp4"

Write-Host "`n✓ All tests completed!" -ForegroundColor Green
