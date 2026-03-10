# AutoCaptions API Quick Reference

## 🚀 Quick Start (30 seconds)

```bash
cd backend
python -m venv venv
source venv/bin/activate     # or: venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
python run.py                # Server at http://localhost:8000
```

**First request:**
```bash
curl http://localhost:8000/health
```

## 🔑 Authentication

### Get Tokens
```bash
# Register
POST /api/v1/auth/register
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePassword123",
  "first_name": "John"
}

# Login
POST /api/v1/auth/login
{
  "email": "john@example.com",
  "password": "SecurePassword123"
}

Response:
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### Use Token
```bash
# Include in header
Authorization: Bearer {access_token}
```

## 📹 Video Upload

```bash
POST /api/v1/videos/upload
File: video.mp4

Headers:
Authorization: Bearer {token}

Response:
{
  "video_id": 42,
  "transcription_id": 15,
  "status": "pending"
}
```

## 📝 Transcription

### Check Status
```bash
GET /api/v1/transcriptions/{id}/status

Response:
{
  "status": "completed|pending|processing|failed",
  "progress": 0.5,
  "word_count": 150,
  "processing_time": 12.4
}
```

### Process Synchronously
```bash
POST /api/v1/transcriptions/{id}/process

Response: (Complete transcription with segments)
{
  "raw_text": "...",
  "segments": [{
    "id": 0,
    "start": 0.0,
    "end": 2.5,
    "text": "Hello there",
    "confidence": 0.95
  }],
  "processing_time": 12.4
}
```

### Get Segments
```bash
GET /api/v1/transcriptions/{id}

Response: (Full transcription with all segments)
```

### Export Captions
```bash
POST /api/v1/transcriptions/{id}/export

Request:
{
  "format": "json|srt|vtt|txt",
  "include_timestamps": true,
  "include_confidence": false
}

Response: File download
```

## 📚 All Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| GET | `/` | API info |
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/refresh` | Refresh token |
| GET | `/api/v1/auth/me` | Get profile |
| PUT | `/api/v1/auth/me` | Update profile |
| POST | `/api/v1/videos/upload` | Upload video |
| GET | `/api/v1/videos` | List videos |
| GET | `/api/v1/videos/{id}` | Get video |
| DELETE | `/api/v1/videos/{id}` | Delete video |
| GET | `/api/v1/transcriptions/{id}/status` | Check status |
| GET | `/api/v1/transcriptions/{id}` | Get transcription |
| POST | `/api/v1/transcriptions/{id}/process` | Process transcription |
| POST | `/api/v1/transcriptions/{id}/export` | Export captions |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test
pytest tests/test_auth.py -v

# With coverage
pytest --cov=app tests/

# Watch mode
pytest-watch
```

## 🐳 Docker

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop
docker-compose down

# Access: http://localhost:8000
```

## 📊 Database

```bash
# SQLite (development)
sqlite3 test.db
> .tables
> SELECT * FROM users;
> .quit

# PostgreSQL (production)
psql -U postgres -d autocaptions
# \dt - list tables
# \d videos - show table structure
# \q - exit
```

## 🔧 Common Tasks

### Reset Database
```python
python -c "from app.db.database import drop_all_tables, create_all_tables; drop_all_tables(); create_all_tables()"
```

### Access API Docs
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

### Debug Mode
```python
# In your code
from app.core.logging import logger
logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")
```

### View Logs
```bash
# Development (console)
# tail -f logs/autocaptions.log

# Production
docker-compose logs -f backend
```

## 🚨 Common Issues

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `lsof -i :8000` then `kill -9 <PID>` |
| Module not found | Ensure `venv` is activated |
| Database locked | Reset: `drop_all_tables()` then `create_all_tables()` |
| Whisper failed | Ensure FFmpeg installed: `ffmpeg -version` |
| CORS error | Check `.env` CORS_ORIGINS setting |

## 📦 Key Dependencies

```
fastapi==0.104.1           # Web framework
sqlalchemy==2.0.23         # ORM
openai-whisper==20231117   # Transcription
python-jose==3.3.0         # JWT
bcrypt==4.1.1             # Password hashing
psycopg2==2.9.9           # PostgreSQL driver
```

## 🎯 Project Structure

```
backend/
├── app/
│   ├── api/routes/      # Endpoints
│   ├── services/        # Business logic
│   ├── models/          # Database schemas
│   ├── schemas/         # Request/response
│   ├── core/            # Config, security
│   └── utils/           # File handling
├── tests/               # Unit tests
├── uploads/             # Video storage
├── logs/                # Application logs
├── requirements.txt
├── .env.example
└── run.py              # Entry point
```

## 🔒 Environment Variables

```bash
# Core
DEBUG=True/False
SECRET_KEY=your-secret-key
PROJECT_NAME=AutoCaptions

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# Database
DATABASE_URL=postgresql+psycopg2://user:pass@localhost/db

# Whisper
WHISPER_MODEL=base              # tiny/base/small/medium/large
WHISPER_DEVICE=cpu              # cpu or cuda

# Logging
LOG_LEVEL=INFO                  # DEBUG/INFO/WARNING/ERROR

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Uploads
MAX_UPLOAD_SIZE_MB=500
ALLOWED_VIDEO_FORMATS=mp4,mov,webm
```

## 📎 Response Codes

```
200 OK                 - Success
201 Created            - Resource created
202 Accepted           - Request accepted (async)
204 No Content         - Success with no body
400 Bad Request        - Invalid request
401 Unauthorized       - Auth required
403 Forbidden          - No permission
404 Not Found          - Resource not found
409 Conflict           - Resource exists
422 Unprocessable      - Validation failed
500 Internal Error     - Server error
```

## 🎬 Full Example Workflow

```bash
# 1. Start server
python run.py

# 2. Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"Pass123"}'

# 3. Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"Pass123"}' | jq -r '.access_token')

# 4. Upload video
curl -X POST http://localhost:8000/api/v1/videos/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@video.mp4"

# 5. Process transcription
curl -X POST http://localhost:8000/api/v1/transcriptions/1/process \
  -H "Authorization: Bearer $TOKEN"

# 6. Export captions
curl -X POST http://localhost:8000/api/v1/transcriptions/1/export \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"format":"srt"}' \
  -o captions.srt
```

## 💡 Tips

- **Development**: Use SQLite for simplicity
- **Production**: Use PostgreSQL with connection pooling
- **Transcription**: Start with `small` model, upgrade if accuracy needed
- **GPU**: Use CUDA for faster processing if available
- **Testing**: Use `pytest` with fixtures for cleaner tests
- **Logging**: Check logs for detailed error messages
- **API Docs**: Always check `/docs` for live examples

## 🔗 Useful Links

- FastAPI: https://fastapi.tiangolo.com/
- Whisper: https://github.com/openai/whisper
- SQLAlchemy: https://docs.sqlalchemy.org/
- Pydantic: https://docs.pydantic.dev/
- JWT: https://jwt.io/

## 📞 Support Files

- `README.md` - Full documentation
- `ARCHITECTURE.md` - System design
- `DEVELOPMENT.md` - Setup guide
- `FRONTEND_INTEGRATION.md` - Frontend integration
- `example_client.py` - Python client example
- `/docs` - Interactive API documentation
