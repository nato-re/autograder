#!/bin/bash
# Run script for Autograder API

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup.sh first"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Load environment variables from .env if it exists
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ main.py not found. Are you in the correct directory?"
    exit 1
fi

# Go to parent directory to run as module
cd ..

echo "🚀 Starting Autograder API server..."
echo ""
echo "📍 API will be available at:"
echo "   - Server: http://localhost:${AUTOGRADER_PORT:-8000}"
echo "   - Swagger UI: http://localhost:${AUTOGRADER_PORT:-8000}/docs"
echo "   - ReDoc: http://localhost:${AUTOGRADER_PORT:-8000}/redoc"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the API
python -m refactor_autograder.main

