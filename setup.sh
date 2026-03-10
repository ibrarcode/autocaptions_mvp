#!/bin/bash
# AutoCaptions MVP - Setup Script for macOS/Linux
# This script sets up the development environment

echo "========================================"
echo "AutoCaptions MVP - Setup Script" 
echo "========================================"

# Check if Python is installed
echo -e "\nChecking Python installation..."
python_version=$(python3 --version 2>&1)
if [ $? -ne 0 ]; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.10+ from https://www.python.org"
    exit 1
fi
echo "Found: $python_version"

# Check if FFmpeg is installed
echo -e "\nChecking FFmpeg installation..."
if ! command -v ffmpeg &> /dev/null; then
    echo "Warning: FFmpeg not found"
    echo "Install with: brew install ffmpeg (macOS) or apt-get install ffmpeg (Linux)"
    echo "Or download from: https://ffmpeg.org/download.html"
else
    ffmpeg_version=$(ffmpeg -version 2>&1 | head -1)
    echo "$ffmpeg_version"
fi

# Navigate to backend directory
if [ -d "backend" ]; then
    cd backend
    echo -e "\nChanged directory to: backend"
elif [ -f ".env" ]; then
    echo -e "\nAlready in backend directory"
else
    echo "Error: Must run from autocaptionsmvp root directory"
    exit 1
fi

# Create virtual environment
echo -e "\nCreating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv venv
    if [ $? -eq 0 ]; then
        echo "Virtual environment created successfully"
    else
        echo "Error creating virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo -e "\nActivating virtual environment..."
source venv/bin/activate
if [ $? -eq 0 ]; then
    echo "Virtual environment activated"
else
    echo "Error activating virtual environment"
    exit 1
fi

# Upgrade pip
echo -e "\nUpgrading pip..."
python -m pip install --upgrade pip --quiet
if [ $? -eq 0 ]; then
    echo "Pip upgraded successfully"
fi

# Install dependencies
echo -e "\nInstalling dependencies..."
echo "This may take several minutes..."
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "Dependencies installed successfully"
else
    echo "Error installing dependencies"
    exit 1
fi

# Create uploads directory
echo -e "\nCreating uploads directory..."
if [ ! -d "uploads" ]; then
    mkdir -p uploads
    echo "Uploads directory created"
else
    echo "Uploads directory already exists"
fi

# Initialize database
echo -e "\nInitializing database..."
python -c "from app.db.database import create_all_tables; create_all_tables()" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "Database initialized successfully"
else
    echo "Database initialization may require tables to be created on first run"
fi

# Summary
echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo -e "\nTo start the server, run:"
echo "  python run.py"
echo -e "\nServer will be available at:"
echo "  http://localhost:8000"
echo "  http://localhost:8000/docs (API documentation)"
echo -e "\nVirtual environment can be deactivated with:"
echo "  deactivate"
echo ""
