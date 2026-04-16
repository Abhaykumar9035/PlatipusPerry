#!/bin/bash
# Run Backend on Linux/macOS
# This script activates the virtual environment and starts the FastAPI server

echo "Starting Local Chatbot Backend..."
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run setup.sh first"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Start the server
echo ""
echo "Starting FastAPI server..."
echo "Server will be available at: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python backend/app.py
