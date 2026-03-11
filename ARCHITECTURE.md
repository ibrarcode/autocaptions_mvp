# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend Applications                    │
│              (React, Vue, Mobile, Web Client, etc.)             │
└──────────────────────────┬──────────────────────────────────────┘
                           │ REST API (JSON)
                           │ HTTPS/HTTP
                           ▼
┌────────────────────────────────────────────────────────────────┐
│                        FastAPI Backend                         │
│                                                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐      │
│  │ HTTP Routes  │  │ Middleware   │  │ Exception        │      │
│  │              │  │              │  │ Handlers         │      │
│  │ - Auth       │  │ - CORS       │  │                  │      │
│  │ - Videos     │  │ - GZIP       │  │ - Custom errors  │      │
│  │ - Captions   │  │ - Logging    │  │ - Validation     │      │
│  │ - Health     │  │              │  │ - 400/401/500    │      │
│  └──────────────┘  └──────────────┘  └──────────────────┘      │
└──────┬────────────────────────────────────────────────────────┬┘
       │                                                        │
       ▼                                                        ▼
┌──────────────────────────────┐      ┌──────────────────────────────┐
│   Database Layer             │      │  Service Layer               │
│                              │      │                              │
│  ┌────────────────────────┐  │      │  ┌──────────────────────┐    │
│  │   SQLAlchemy ORM       │  │      │  │ WhisperTranscriber   │    │
│  │                        │  │      │  │                      │    │
│  │  - Users               │  │      │  │ - Audio extraction   │    │
│  │  - Videos              │  │      │  │ - Transcription      │    │
│  │  - Transcriptions      │  │      │  │ - Segment processing │    │
│  │                        │  │      │  │ - Confidence scoring │    │
│  └────────────────────────┘  │      │  └──────────────────────┘    │
│                              │      │                              │
│  PostgreSQL / SQLite         │      │  ┌──────────────────────┐    │
└──────────────────────────────┘      │  │ CaptionExporter      │    │
                                      │  │                      │    │
                                      │  │ - SRT export         │    │
                                      │  │ - VTT export         │    │
                                      │  │ - JSON export        │    │
                                      │  │ - TXT export         │    │
                                      │  └──────────────────────┘    │
                                      │                              │
                                      │  ┌──────────────────────┐    │
                                      │  │ UserService          │    │
                                      │  │ VideoService         │    │
                                      │  │ TranscriptionService │    │
                                      │  └──────────────────────┘    │
                                      └──────────────────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│   External Systems (Optional)    │
│                                  │
│  ┌──────────────────────────┐    │
│  │ File System              │    │
│  │ - uploads/ directory     │    │
│  │ - logs/ directory        │    │
│  └──────────────────────────┘    │
│                                  │
│  ┌──────────────────────────┐    │
│  │ Redis (Optional)         │    │
│  │ - Task queue (Celery)    │    │
│  │ - Cache layer            │    │
│  └──────────────────────────┘    │
└──────────────────────────────────┘
```

## Data Flow - Video Transcription

```
1. USER UPLOAD
   ├─ Client sends PUT request with video file
   ├─ FastAPI validates file (format, size)
   ├─ File saved to uploads/ directory
   ├─ Video record created in database
   ├─ Transcription record created (status: pending)
   └─ Response returned to client

2. TRANSCRIPTION PROCESSING
   ├─ Client polls /api/v1/transcriptions/{id}/status
   ├─ Or calls /api/v1/transcriptions/{id}/process (sync)
   ├─ WhisperTranscriber service:
   │  ├─ Extract audio from video (FFmpeg)
   │  ├─ Load Whisper model (first time only)
   │  ├─ Transcribe audio to text
   │  ├─ Generate segments with timestamps
   │  └─ Calculate confidence scores
   ├─ Results saved to database
   └─ Status updated to 'completed' or 'failed'

3. CAPTION RETRIEVAL
   ├─ Client requests GET /api/v1/transcriptions/{id}
   ├─ Complete transcription with segments returned
   ├─ Client renders captions synced to video playback
   └─ Optional: Export to SRT/VTT/JSON format

4. EXPORT/DOWNLOAD
   ├─ Client requests POST /api/v1/transcriptions/{id}/export
   ├─ CaptionExporter formats segments
   ├─ File downloaded to client
   └─ Format: SRT, VTT, JSON, or TXT
```

## Database Schema

```
┌──────────────────┐
│ USERS            │
├──────────────────┤
│ id (PK)          │
│ username         │ ◄──┐
│ email            │    │
│ hashed_password  │    │
│ first_name       │    │
│ last_name        │    │
│ is_active        │    │
│ created_at       │    │
│ updated_at       │    │
└──────────────────┘    │
                        │ 1:N
                        │
                    ┌───┴────────────┐
                    │ VIDEOS         │
                    ├────────────────┤
                    │ id (PK)        │
                    │ user_id (FK)   ├──┐
                    │ filename       │  │
                    │ original_name  │  │
                    │ file_path      │  │
                    │ file_size      │  │
                    │ duration       │  │
                    │ format         │  │
                    │ upload_ts      │  │
                    │ created_at     │  │
                    │ updated_at     │  │
                    └────────────────┘  │
                                        │ 1:1
                    ┌───────────────────┤
                    │ TRANSCRIPTIONS    │
                    ├───────────────────┤
                    │ id (PK)           │
                    │ video_id (FK)     │
                    │ raw_text          │
                    │ status            │
                    │ segments (JSON)   │
                    │ language          │
                    │ word_count        │
                    │ avg_confidence    │
                    │ processing_time   │
                    │ error_message     │
                    │ created_at        │
                    │ updated_at        │
                    └───────────────────┘

Status Enum:
- pending
- processing
- completed
- failed

Segment Structure (JSON):
{
  "id": 0,
  "start": 0.0,
  "end": 2.5,
  "text": "...",
  "confidence": 0.95,
  "speaker": null
}
```

## Module Dependency Graph

```
app/
├── core/
│   ├── config.py          - Settings (env vars)
│   ├── logging.py         - Logger setup
│   ├── security.py        - JWT, bcrypt
│   └── exceptions.py      - Custom exceptions
│
├── db/
│   └── database.py        - SQLAlchemy config
│
├── models/
│   └── models.py          - ORM models (uses db/)
│
├── schemas/
│   └── schemas.py         - Pydantic models
│
├── services/
│   ├── db_service.py      - Database operations (uses models/)
│   ├── whisper_service.py - Transcription (uses utils/)
│   └── export_service.py  - Caption export
│
├── utils/
│   └── file_handler.py    - File operations
│
├── api/
│   └── routes/
│       ├── auth.py        - Requires: security, db_service, schemas
│       ├── videos.py      - Requires: db_service, file_handler, schemas
│       ├── transcriptions.py - Requires: db_service, whisper, export, schemas
│       └── health.py      - Requires: config, schemas
│
└── main.py                - FastAPI setup (aggregates all)
```

## Configuration Hierarchy

```
System Default (hardcoded)
         ↓
Environment Variables (.env file)
         ↓
Settings class (pydantic_settings)
         ↓
Application Runtime
```

Example:
```python
# app/core/config.py
class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./test.db"  # Default
    # Overridden by .env file
    # Accessed via: settings.DATABASE_URL
```

## Request-Response Cycle

```
1. CLIENT REQUEST
   └─ HTTP POST /api/v1/auth/login
      └─ Headers: Content-Type: application/json
      └─ Body: {"email": "...", "password": "..."}

2. FASTAPI PROCESSING
   ├─ CORS middleware: Check origins
   ├─ Request logging: Log incoming request
   ├─ Route matching: Find matching endpoint
   ├─ Pydantic validation: Validate request body
   │  └─ If invalid: 422 Unprocessable Entity
   └─ Execute handler function
      └─ Database operations (dependency injection)
      └─ Business logic (services)
      └─ Response construction

3. ERROR HANDLING (if needed)
   ├─ BaseAPIException: Custom error handler
   ├─ RequestValidationError: Validation error handler
   └─ General Exception: Catch-all error handler

4. RESPONSE GENERATION
   ├─ Serialize response (Pydantic model)
   ├─ Apply GZIP compression (if > 500 bytes)
   ├─ Log response status
   └─ Return to client

5. CLIENT RECEIVES
   └─ HTTP 200/201/400/401/etc
      └─ Headers: Content-Type, Content-Length, etc.
      └─ Body: JSON response
```

## Security Architecture

```
┌─────────────────────────────────────────────────┐
│ Authentication Layer (JWT)                      │
├─────────────────────────────────────────────────┤
│                                                 │
│  1. Register:                                   │
│     ├─ Email + Password ──► Hash (bcrypt)       │
│     └─ Store hash in database                   │
│                                                 │
│  2. Login:                                      │
│     ├─ Email + Password ──► Verify (bcrypt)     │
│     ├─ Create access token (60 min)             │
│     ├─ Create refresh token (7 days)            │
│     └─ Return to client                         │
│                                                 │
│  3. Protected Request:                          │
│     ├─ Extract token from Authorization header  │
│     ├─ Verify signature (JWT)                   │
│     ├─ Check expiration                         │
│     ├─ Extract user ID from claims              │
│     └─ Proceed with request                     │
│                                                 │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ Authorization Layer (User Verification)         │
├─────────────────────────────────────────────────┤
│                                                 │
│  1. Video Access:                               │
│     ├─ User requests: GET /api/v1/videos/{id}   │
│     ├─ Verify video ownership (user_id match)   │
│     └─ Return or deny                           │
│                                                 │
│  2. Transcription Access:                       │
│     ├─ Verify user owns the video               │
│     └─ Allow transcription operations           │
│                                                 │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ Data Protection                                 │
├─────────────────────────────────────────────────┤
│                                                 │
│  1. Passwords: bcrypt hashing                   │
│  2. Tokens: HS256 JWT signature                 │
│  3. Files: Filename sanitization                │
│  4. Database: SQLAlchemy parameterized queries  │
│  5. CORS: Configurable origins                  │
│                                                 │
└─────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌────────────────────────────────────┐
│         Client (Browser)           │
│                                    │
│  User makes request to app         │
└────────────────┬───────────────────┘
                 │ HTTPS
                 ▼
┌────────────────────────────────────┐
│      Nginx (Reverse Proxy)         │
│                                    │
│  ├─ SSL/TLS termination            │
│  ├─ Load balancing                 │
│  ├─ Static file serving            │
│  └─ Gzip compression               │
└────────────────┬───────────────────┘
                 │ HTTP
                 ▼
┌────────────────────────────────────┐
│  Gunicorn (WSGI App Server)        │
│                                    │
│  ├─ Worker 1 (UvicornWorker)       │
│  ├─ Worker 2 (UvicornWorker)       │
│  └─ Worker N (UvicornWorker)       │
└────────────────┬───────────────────┘
                 │
    ┌────────────┼────────────┐
    │            │            │
    ▼            ▼            ▼
┌──────────┐ ┌────────┐ ┌──────────┐
│PostgreSQL│ │ Redis  │ │File Store│
│Database  │ │(Cache) │ │(uploads/)│
└──────────┘ └────────┘ └──────────┘
```

## Error Handling Strategy

```
Level 1: Input Validation
├─ Pydantic models validate request data
├─ Return 422 Unprocessable Entity if invalid
└─ Specific field-level error messages

Level 2: Business Logic
├─ Custom BaseAPIException classes
├─ Validate business rules
├─ Return 400/401/403/404/409 as needed
└─ Descriptive error messages

Level 3: Database
├─ Relationship constraints
├─ Unique violations → 409 Conflict
├─ Not found → 404 Not Found
└─ Transaction rollback on error

Level 4: Catch-All
├─ Unexpected exceptions → 500 Internal Error
├─ Log full traceback in DEBUG mode
├─ Hide details in production
└─ Return safe error message

Response format (all errors):
{
  "status_code": int,
  "error_code": str,
  "message": str,
  "details": dict | null
}
```

## Performance Optimization

```
Frontend
    ↓
1. CORS preflight caching
   └─ Browser caches OPTIONS responses

2. Compression
   ├─ GZIP for responses > 500 bytes
   └─ Reduces bandwidth by ~70%

3. Connection pooling (Database)
   ├─ PostgreSQL: 20 connections + 40 overflow
   ├─ Reuse connections across requests
   └─ Faster database access

4. Model caching (Whisper)
   ├─ Load model once at startup
   ├─ Reuse for all transcriptions
   └─ Faster transcription (no reload)

5. Async I/O
   ├─ FastAPI supports async/await
   ├─ Non-blocking file operations
   └─ Higher concurrency

6. Status polling strategy
   ├─ Client-side: Exponential backoff
   ├─ Start: 1 second interval
   ├─ Max: 30 second interval
   └─ Reduces server load

Backend        Database
   ↑               ↑
```

## Scaling Considerations

### Vertical Scaling (Single Server)
- Increase CPU, RAM, GPU
- Use Laravel models for faster transcription
- Connection pool: 30-50 connections

### Horizontal Scaling (Multiple Servers)
- Load balancer (Nginx, HAProxy)
- Shared PostgreSQL database
- Redis for session caching
- Shared file storage (NFS, S3)

### Async Task Queue (Production)
```
FastAPI
   └─ Celery task: start_transcription()
      └─ Worker pool processes videos
         ├─ Worker 1: transcribe video_1
         ├─ Worker 2: transcribe video_2
         └─ Worker N: transcribe video_N
```

This architecture provides:
- ✅ Separation of concerns
- ✅ Modularity and testability
- ✅ Security by design
- ✅ Scalability
- ✅ Maintainability
- ✅ Production-readiness
