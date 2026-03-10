# Development Setup Guide

## Initial Setup

### Step 1: Clone Repository

```bash
cd c:\autocaptionsmvp\backend
```

### Step 2: Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: System Dependencies

**FFmpeg Installation (required for audio extraction):**

**Windows:**
```bash
# Using chocolatey
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install ffmpeg
```

### Step 5: Environment Configuration

```bash
# Create .env file from example
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your editor
```

**Important variables:**
```bash
DEBUG=True                          # For development
SECRET_KEY=your-dev-secret-key      # Minimum 32 characters
DATABASE_URL=sqlite:///./test.db    # SQLite for development
WHISPER_MODEL=base                  # tiny/base/small/medium/large
UPLOAD_DIR=./uploads
```

### Step 6: Initialize Database

```bash
python -c "from app.db.database import create_all_tables; create_all_tables()"
```

Or in Python:
```python
from app.db.database import create_all_tables
create_all_tables()
```

### Step 7: Run Development Server

```bash
python run.py
# or
uvicorn app.main:app --reload --log-level debug
```

Server will be available at: http://localhost:8000

## Development Workflow

### API Documentation

OpenAPI/Swagger UI: http://localhost:8000/docs
Alternative UI: http://localhost:8000/redoc

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py

# Run with coverage report
pytest --cov=app tests/

# Run tests in watch mode
pytest-watch
```

### Code Formatting & Linting

**Format with Black:**
```bash
pip install black
black app/ tests/
```

**Lint with flake8:**
```bash
pip install flake8
flake8 app/ tests/
```

**Type checking with mypy:**
```bash
pip install mypy
mypy app/
```

### Database Management

**Reset database (development only):**
```python
from app.db.database import drop_all_tables, create_all_tables
drop_all_tables()
create_all_tables()
```

**Using SQLite:**
```bash
# Browse database
sqlite3 test.db

# Common commands:
# .tables              - List all tables
# .schema videos       - Show table structure
# SELECT * FROM users; - Query data
# .quit               - Exit
```

**Using PostgreSQL (if configured):**
```bash
# Connect to database
psql -U postgres -d autocaptions

# Common commands:
# \dt              - List tables
# \d videos        - Show table structure
# SELECT * FROM users; - Query data
# \q              - Exit
```

## Debugging

### Enable Debug Logging

In `.env`:
```bash
LOG_LEVEL=DEBUG
DEBUG=True
```

### Debug Mode in Python

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from app.core.logging import logger
logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")
```

### Interactive Terminal

```bash
# Start IPython
pip install ipython
ipython

# In IPython
from app.models.models import User
from app.db.database import SessionLocal
db = SessionLocal()
users = db.query(User).all()
print(users)
```

### Visual Studio Code Debugging

1. Install Python extension
2. Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "FastAPI",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/backend/run.py",
            "console": "integratedTerminal",
            "jinja": true,
            "justMyCode": true,
            "env": {
                "PYTHONUNBUFFERED": "1",
                "DEBUG": "True"
            }
        }
    ]
}
```

## Using Optional Features

### Redis (for task queue)

**Install Redis:**

**Windows:**
```bash
# Using Windows Subsystem for Linux (WSL2)
wsl
sudo apt-get update
sudo apt-get install redis-server
redis-server
```

Or use Docker:
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

**macOS:**
```bash
brew install redis
redis-server
```

**Linux:**
```bash
sudo apt-get install redis-server
sudo service redis-server start
```

**In `.env`:**
```bash
REDIS_URL=redis://localhost:6379/0
```

### PostgreSQL (production-grade database)

**Install PostgreSQL:**

**Windows:**
- Download from https://www.postgresql.org/download/windows/
- Run installer

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux:**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo service postgresql start
```

**Setup database:**
```bash
# Login as postgres user
psql -U postgres

# In psql:
CREATE USER autocaptions WITH PASSWORD 'your_password';
CREATE DATABASE autocaptions OWNER autocaptions;
GRANT ALL PRIVILEGES ON DATABASE autocaptions TO autocaptions;
\q
```

**In `.env`:**
```bash
DATABASE_URL=postgresql+psycopg2://autocaptions:your_password@localhost:5432/autocaptions
```

## Common Development Tasks

### Creating a New Endpoint

1. Create route file in `app/api/routes/`:
```python
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/new", tags=["New Feature"])

@router.get("")
def get_new_feature():
    return {"message": "New feature"}
```

2. Register in `app/main.py`:
```python
from app.api.routes import new_feature
app.include_router(new_feature.router)
```

### Adding a Database Model

1. Create model in `app/models/models.py`:
```python
from app.db.database import Base
from sqlalchemy import Column, Integer, String

class NewModel(Base):
    __tablename__ = "new_models"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
```

2. Create service in `app/services/db_service.py`:
```python
class NewModelService:
    @staticmethod
    def create(db: Session, name: str):
        model = NewModel(name=name)
        db.add(model)
        db.commit()
        return model
```

3. Create schema in `app/schemas/schemas.py`:
```python
from pydantic import BaseModel

class NewModelResponse(BaseModel):
    id: int
    name: str
    
    class Config:
        from_attributes = True
```

### Writing Tests

Create test file in `tests/test_*.py`:
```python
import pytest

def test_my_feature():
    """Test description."""
    result = my_function()
    assert result == expected_value

@pytest.mark.asyncio
async def test_async_feature():
    """Test async function."""
    result = await my_async_function()
    assert result is not None
```

## Troubleshooting

### Port Already in Use

```bash
# On Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# On macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### Database Lock Error

```python
# Reset database
from app.db.database import drop_all_tables, create_all_tables
drop_all_tables()
create_all_tables()
```

### ImportError: No module named 'app'

Ensure you're running from the `backend` directory:
```bash
cd backend
python run.py
```

### Whisper Model Download Issues

Whisper models are downloaded automatically on first use. To pre-download:
```python
import whisper
whisper.load_model("base")
```

### CUDA Not Detected

If using GPU but CUDA not found:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## Performance Tips

1. **Hot reload disabled in production**: `reload=False` in gunicorn
2. **Use connection pooling**: Enabled by default for PostgreSQL
3. **Cache Whisper model**: Model loaded once on startup
4. **Batch processing**: Process multiple videos sequentially
5. **Compression**: GZIP enabled for responses > 500 bytes

## Project Structure Review

```
backend/
├── app/                    # Application code
│   ├── api/               # Route handlers
│   ├── core/              # Core configuration
│   ├── db/                # Database setup
│   ├── models/            # ORM models
│   ├── schemas/           # Pydantic schemas
│   ├── services/          # Business logic
│   ├── utils/             # Utility functions
│   └── main.py            # FastAPI app
├── tests/                 # Test suite
├── uploads/               # Video storage
├── logs/                  # Application logs
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
├── run.py                # Entry point
└── README.md             # Documentation
```

## Next Steps

1. ✅ Install dependencies
2. ✅ Configure environment
3. ✅ Initialize database
4. ✅ Run development server
5. ✅ Test API endpoints
6. ✅ Implement features
7. ✅ Write tests
8. ✅ Deploy to production

Enjoy developing! 🚀
