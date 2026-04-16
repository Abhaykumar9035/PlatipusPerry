# Quick Start Guide for Local Chatbot

## Windows Users

### 1. First Time Setup
Open PowerShell and run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\setup.ps1
```

### 2. Start the Chatbot
Run:
```powershell
.\run.ps1
```

Then open http://localhost:8000 in your browser.

---

## Linux/macOS Users

### 1. First Time Setup
Open Terminal and run:
```bash
chmod +x setup.sh
./setup.sh
```

### 2. Start the Chatbot
Run:
```bash
chmod +x run.sh
./run.sh
```

Then open http://localhost:8000 in your browser.

---

## Prerequisites

Before running the setup, make sure:

1. **Python 3.9+** is installed
   - Windows: Download from https://www.python.org/
   - macOS: `brew install python3`
   - Linux: `sudo apt install python3`

2. **Ollama** is installed and running
   - Download: https://ollama.ai
   - Start it before running the chatbot

3. **Required Ollama Models**:
   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```

---

## Important Notes

- ⚠️ **Ollama must be running** before you start the backend
- ✅ The setup script creates a `.venv` folder with isolated dependencies
- 🔒 No external APIs or internet connection needed
- 💾 All data is stored locally in the `data/` folder

---

## Troubleshooting

### Setup fails with "Python not found"
- Install Python 3.9+ from https://www.python.org/
- Make sure it's added to your PATH

### "Ollama not responding"
- Make sure Ollama is installed and running
- Check http://localhost:11434 in your browser
- On macOS/Linux, you might need to run `ollama serve`

### "Address already in use"
- Another app is using port 8000
- Change the port: `set PORT=8001` then run backend

### Virtual environment issues
- Delete `.venv` folder and run setup again
- Make sure you're not using a global Python interpreter

---

## What Gets Installed

The setup script will:
1. ✓ Create Python virtual environment (`.venv/`)
2. ✓ Install Python dependencies (FastAPI, ChromaDB, etc.)
3. ✓ Create data directories
4. ✓ Pull Ollama models (if Ollama is running)

---

## File Structure After Setup

```
Project Jarvis/
├── .venv/                    # Python virtual environment
├── backend/                  # FastAPI backend
│   └── app.py               # Main server
├── frontend/                # Web UI
│   ├── index.html           # Chat interface
│   ├── app.js              # Frontend logic
│   └── style.css           # Styling
├── data/                    # Local storage
│   ├── chroma_db/           # Vector database
│   └── memory.json          # Conversations
├── setup.ps1/setup.sh       # Setup scripts
└── run.ps1/run.sh          # Run scripts
```

---

## How It Works

1. **Frontend** → Browser accesses http://localhost:8000
2. **Backend** → FastAPI server receives chat messages
3. **Processing** → 
   - Embeds text with Ollama
   - Searches vector database
   - Calls LLM for response
   - Stores in local memory
4. **Response** → Returns to browser in real-time

All local. No cloud. No APIs.

---

Enjoy your local AI chatbot! 🤖
