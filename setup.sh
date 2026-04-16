#!/bin/bash
# Local Chatbot Setup Script for Linux/macOS

set -e

echo "================================================"
echo "   Local Chatbot Setup - Linux/macOS"
echo "================================================"
echo ""

# Check if Python is installed
echo "Checking for Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ $PYTHON_VERSION found"
else
    echo "✗ Python not found. Please install Python 3.9+"
    exit 1
fi

# Check if Ollama is available
echo "Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✓ Ollama found"
else
    echo "⚠ Ollama not found. Please ensure Ollama is installed and running."
    echo "  Download from: https://ollama.ai"
fi
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv .venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip -q
echo "✓ pip upgraded"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip install -r backend/requirements.txt
echo "✓ Dependencies installed"
echo ""

# Create data directories
echo "Creating data directories..."
mkdir -p data/chroma_db
echo "✓ Data directories created"
echo ""

# Check Ollama setup
echo "Checking Ollama..."
if curl -s http://localhost:11434 > /dev/null; then
    echo "✓ Ollama is running"
    
    echo "Pulling required models (this may take a few minutes)..."
    
    echo "Pulling llama3 model..."
    ollama pull llama3
    echo "✓ llama3 model ready"
    
    echo "Pulling nomic-embed-text model..."
    ollama pull nomic-embed-text
    echo "✓ nomic-embed-text model ready"
else
    echo "⚠ Ollama doesn't appear to be running"
    echo "  Make sure Ollama is installed and running before starting the chatbot"
    echo "  You can pull models with:"
    echo "    ollama pull llama3"
    echo "    ollama pull nomic-embed-text"
fi
echo ""

# Display next steps
echo "================================================"
echo "   Setup Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Make sure Ollama is running:"
echo "   ollama serve  (or use your OS's app launcher)"
echo ""
echo "2. Ensure Ollama models are ready:"
echo "   ollama pull llama3"
echo "   ollama pull nomic-embed-text"
echo ""
echo "3. Start the backend server:"
echo "   python backend/app.py"
echo ""
echo "4. Open the frontend in your browser:"
echo "   http://localhost:8000"
echo ""
echo "The virtual environment is already activated in this terminal."
echo "You can now run the backend!"
echo ""
