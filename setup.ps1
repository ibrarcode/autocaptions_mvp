# AutoCaptions MVP - Setup Script for Windows
# This script sets up the development environment

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AutoCaptions MVP - Windows Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Check if Python is installed
Write-Host "`nChecking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.10+ from https://www.python.org" -ForegroundColor Yellow
    exit 1
}
Write-Host "Found: $pythonVersion" -ForegroundColor Green

# Check if FFmpeg is installed
Write-Host "`nChecking FFmpeg installation..." -ForegroundColor Yellow
$ffmpegVersion = ffmpeg -version 2>$null | Select-Object -First 1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Warning: FFmpeg not found" -ForegroundColor Yellow
    Write-Host "Install with: choco install ffmpeg" -ForegroundColor Cyan
    Write-Host "Or download from: https://ffmpeg.org/download.html" -ForegroundColor Cyan
} else {
    Write-Host "$ffmpegVersion" -ForegroundColor Green
}

# Navigate to backend directory
if (Test-Path ".\backend") {
    Set-Location "backend"
    Write-Host "`nChanged directory to: backend" -ForegroundColor Green
} elseif (Test-Path ".\.env") {
    Write-Host "`nAlready in backend directory" -ForegroundColor Green
} else {
    Write-Host "Error: Must run from autocaptionsmvp root directory" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "`nCreating virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists" -ForegroundColor Yellow
} else {
    python -m venv venv
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Virtual environment created successfully" -ForegroundColor Green
    } else {
        Write-Host "Error creating virtual environment" -ForegroundColor Red
        exit 1
    }
}

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
if ($LASTEXITCODE -eq 0) {
    Write-Host "Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "Error activating virtual environment" -ForegroundColor Red
    exit 1
}

# Upgrade pip
Write-Host "`nUpgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "Pip upgraded successfully" -ForegroundColor Green
}

# Install dependencies
Write-Host "`nInstalling dependencies..." -ForegroundColor Yellow
Write-Host "This may take several minutes..." -ForegroundColor Cyan
pip install -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "Error installing dependencies" -ForegroundColor Red
    exit 1
}

# Create uploads directory
Write-Host "`nCreating uploads directory..." -ForegroundColor Yellow
if ((Test-Path "uploads") -eq $false) {
    New-Item -ItemType Directory -Path "uploads" | Out-Null
    Write-Host "Uploads directory created" -ForegroundColor Green
} else {
    Write-Host "Uploads directory already exists" -ForegroundColor Green
}

# Initialize database
Write-Host "`nInitializing database..." -ForegroundColor Yellow
python -c "from app.db.database import create_all_tables; create_all_tables()" 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "Database initialized successfully" -ForegroundColor Green
} else {
    Write-Host "Database initialization may require tables to be created on first run" -ForegroundColor Cyan
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "`nTo start the server, run:" -ForegroundColor Yellow
Write-Host "  python run.py" -ForegroundColor Cyan
Write-Host "`nServer will be available at:" -ForegroundColor Yellow
Write-Host "  http://localhost:8000" -ForegroundColor Cyan
Write-Host "  http://localhost:8000/docs (API documentation)" -ForegroundColor Cyan
Write-Host "`nVirtual environment can be deactivated with:" -ForegroundColor Yellow
Write-Host "  deactivate" -ForegroundColor Cyan
Write-Host ""
