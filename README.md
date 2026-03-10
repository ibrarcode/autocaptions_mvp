# AutoCaptions MVP - Professional Auto-Caption Generator

Build a professional, production-ready auto-caption generator for short-form videos using local Whisper transcription. No external APIs required.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- FFmpeg (for audio extraction)
- PostgreSQL or SQLite (included via SQLite by default)
- Redis (optional, for async task queue)

### Installation

1. **Clone and navigate to backend:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Run server:**
```bash
python run.py
```

Server will start at `http://localhost:8000`

### Docker Deployment

```bash
docker-compose up -d
```

This starts:
- FastAPI backend on port 8000
- PostgreSQL database
- Redis cache

## 📁 Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── routes/           # API endpoints
│   │       ├── auth.py       # Authentication endpoints
│   │       ├── videos.py     # Video upload/management
│   │       ├── transcriptions.py  # Caption retrieval
│   │       └── health.py     # Health check
│   │
│   ├── core/
│   │   ├── config.py         # Settings & environment
│   │   ├── security.py       # JWT & password hashing
│   │   ├── exceptions.py     # Custom exceptions
│   │   └── logging.py        # Logging setup
│   │
│   ├── services/
│   │   ├── db_service.py     # Database operations
│   │   ├── whisper_service.py # Transcription engine
│   │   └── export_service.py # Caption export
│   │
│   ├── models/
│   │   └── models.py         # SQLAlchemy ORM models
│   │
│   ├── schemas/
│   │   └── schemas.py        # Pydantic request/response schemas
│   │
│   ├── utils/
│   │   └── file_handler.py   # File upload/processing
│   │
│   ├── db/
│   │   └── database.py       # Database configuration
│   │
│   └── main.py               # FastAPI app factory
│
├── tests/
│   ├── test_auth.py
│   ├── test_file_handler.py
│   ├── test_export.py
│   └── conftest.py
│
├── uploads/                  # Video storage (gitignored)
├── logs/                     # Application logs (gitignored)
├── requirements.txt
├── .env.example
├── run.py
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🧠 Key Features

### Authentication
- User registration with email validation
- Secure JWT-based authentication
- Token refresh mechanism
- Password hashing with bcrypt

### Video Upload
- Support for MP4, MOV, WEBM, AVI, MKV formats
- Configurable file size limits (default 500MB)
- Automatic video metadata extraction (duration, etc.)
- Unique filename generation per user

### Transcription
- **Local Whisper models**: tiny, base, small, medium, large
- **Segment-based output**: Time-stamped captions with confidence scores
- **Batch processing**: Handle multiple videos sequentially
- **Flexible language detection**: Auto-detect or specify language
- **JSON segments**: Optimized for frontend rendering

### Caption Export
- **SRT format**: SubRip subtitle format
- **WebVTT format**: HTML5 video subtitle format
- **JSON format**: Structured data with metadata
- **Plain text**: Human-readable format with timestamps

### Database
- **User management**: Secure account storage
- **Video tracking**: Upload history and metadata
- **Transcription storage**: Results with segments as JSON
- **Relationship management**: User → Videos → Transcriptions

## 🔌 API Endpoints

### Authentication
```
POST   /api/v1/auth/register      - Create account
POST   /api/v1/auth/login         - Login (returns tokens)
POST   /api/v1/auth/refresh       - Refresh access token
GET    /api/v1/auth/me            - Get current user profile
PUT    /api/v1/auth/me            - Update profile
```

### Videos
```
POST   /api/v1/videos/upload      - Upload video file
GET    /api/v1/videos             - List user's videos
GET    /api/v1/videos/{id}        - Get video metadata
DELETE /api/v1/videos/{id}        - Delete video
```

### Transcriptions
```
GET    /api/v1/transcriptions/{id}/status   - Check transcription status
GET    /api/v1/transcriptions/{id}          - Get complete transcription
POST   /api/v1/transcriptions/{id}/export   - Export in various formats
POST   /api/v1/transcriptions/{id}/process  - Synchronously process
```

### System
```
GET    /health                    - Health check
GET    /                          - API info
GET    /docs                      - Interactive API documentation (Swagger)
GET    /openapi.json              - OpenAPI schema
```

## 📝 Usage Examples

### 1. Register User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePassword123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

Response:
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "is_active": 1,
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### 3. Upload Video
```bash
curl -X POST "http://localhost:8000/api/v1/videos/upload" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/video.mp4"
```

Response:
```json
{
  "video_id": 42,
  "transcription_id": 15,
  "filename": "user_1_20240115_103000_video.mp4",
  "file_size": 5242880,
  "duration": 120.5,
  "status": "pending",
  "message": "Video uploaded successfully. Transcription will start shortly."
}
```

### 4. Process Transcription (Synchronous)
```bash
curl -X POST "http://localhost:8000/api/v1/transcriptions/15/process" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Response:
```json
{
  "id": 15,
  "video_id": 42,
  "raw_text": "Hello there. This is a test video...",
  "status": "completed",
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 2.5,
      "text": "Hello there.",
      "confidence": 0.95,
      "speaker": null
    },
    {
      "id": 1,
      "start": 2.5,
      "end": 5.0,
      "text": "This is a test video.",
      "confidence": 0.92,
      "speaker": null
    }
  ],
  "language": "en",
  "word_count": 45,
  "average_confidence": 0.93,
  "processing_time": 12.4,
  "created_at": "2024-01-15T10:31:00",
  "updated_at": "2024-01-15T10:31:12"
}
```

### 5. Export Captions (SRT)
```bash
curl -X POST "http://localhost:8000/api/v1/transcriptions/15/export" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "format": "srt",
    "include_timestamps": true,
    "include_confidence": false
  }' \
  --output captions.srt
```

SRT Output:
```
1
00:00:00,000 --> 00:00:02,500
Hello there.

2
00:00:02,500 --> 00:00:05,000
This is a test video.
```

### 6. Export Captions (JSON)
```bash
curl -X POST "http://localhost:8000/api/v1/transcriptions/15/export" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "format": "json",
    "include_timestamps": true,
    "include_confidence": true
  }' \
  -o captions.json
```

JSON Output:
```json
{
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 2.5,
      "text": "Hello there.",
      "confidence": 0.95,
      "speaker": null
    }
  ],
  "format": "json",
  "exported_at": "2024-01-15T10:35:00.123456"
}
```

## 🎨 Frontend Integration

### JSON Caption Response for TikTok/Shorts Style Display

```json
{
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 2.5,
      "text": "Hello there",
      "confidence": 0.95,
      "speaker": null
    },
    {
      "id": 1,
      "start": 2.5,
      "end": 5.0,
      "text": "This is a test video",
      "confidence": 0.92,
      "speaker": null
    }
  ]
}
```

**Frontend Implementation Example (React):**

```javascript
// Render captions based on current video time
const renderCaptions = (segments, currentTime) => {
  const currentSegment = segments.find(
    seg => currentTime >= seg.start && currentTime < seg.end
  );
  
  if (!currentSegment) return null;
  
  return (
    <div className="caption-container">
      <p className="caption-text">{currentSegment.text}</p>
      <p className="caption-confidence">
        Confidence: {(currentSegment.confidence * 100).toFixed(0)}%
      </p>
    </div>
  );
};
```

## 🧪 Testing

Run unit tests:
```bash
pytest tests/ -v
pytest tests/ --cov=app  # with coverage report
```

Test coverage includes:
- Authentication & security
- File upload validation
- Caption export formats
- Database operations

## 🔒 Security Considerations

1. **JWT Tokens**: Short-lived access tokens (60 min) + refresh tokens
2. **Password Hashing**: Bcrypt with salt for secure storage
3. **CORS**: Configurable origins for frontend access
4. **Input Validation**: Pydantic models for type safety
5. **File Validation**: Size limits and format checking
6. **Error Handling**: Never expose internal details in production

## 📊 Performance Notes

### Transcription Processing
- **Model sizes**: Larger models (medium, large) = better accuracy, slower
- **Device**: GPU (CUDA) much faster than CPU, requires compatible hardware
- **Audio bitrate**: Higher quality audio = slower transcription
- **Video size limits**: 500MB default (configurable)

### Database
- Connection pooling enabled for PostgreSQL
- SQLite suitable for development/small deployments
- Segments stored as JSON for flexible querying

### Optimization Tips
1. Use smaller Whisper models (tiny/base) for faster processing
2. Enable GPU acceleration if hardware available
3. Implement async task queue (Celery) for production
4. Cache common segments with Redis
5. Use CDN for video delivery

## 🚀 Production Deployment

### Requirements
1. PostgreSQL database
2. Redis for task queue
3. Dedicated GPU (optional but recommended)
4. Nginx/HAProxy as reverse proxy
5. HTTPS/TLS certificates

### Environment Variables
```bash
DEBUG=False
DATABASE_URL=postgresql+psycopg2://user:pass@db:5432/autocaptions
SECRET_KEY=your-production-secret-key-minimum-32-chars
WHISPER_DEVICE=cuda  # if GPU available
LOG_LEVEL=INFO
```

### Running with Gunicorn
```bash
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAI Whisper GitHub](https://github.com/openai/whisper)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Validation](https://docs.pydantic.dev/)

## 📄 License

This project is provided as-is for educational and commercial use.

## 🤝 Contributing

Contributions welcome! Please follow the existing code style and include tests for new features.
