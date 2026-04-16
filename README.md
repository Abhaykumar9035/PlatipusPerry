# 🤖 Local Chatbot

A **fully local, modular chatbot application** with strict environment isolation and clean architecture. Everything runs completely offline with no external APIs or cloud dependencies.

## 🎯 Features

- **Local LLM**: Powered by Ollama (llama3 model)
- **Vector Database**: ChromaDB for semantic search
- **Local Embeddings**: Ollama's nomic-embed-text model
- **Memory Layer**: Persistent conversation memory
- **Production Architecture**: Modular, replaceable components
- **Clean UI**: Modern, responsive chat interface
- **Environment Isolation**: Dedicated Python virtual environment
- **Zero Dependencies**: No external APIs or internet required

## 📁 Project Structure

```
local-chatbot/
├── backend/
│   ├── app.py              # FastAPI application
│   ├── config.py           # Configuration settings
│   ├── routes.py           # API routes
│   ├── requirements.txt    # Python dependencies
│   ├── __init__.py
│   └── services/
│       ├── __init__.py
│       ├── llm.py          # LLM service (Ollama)
│       ├── embeddings.py   # Embeddings service
│       ├── vector_store.py # ChromaDB operations
│       ├── memory.py       # Memory service
│       └── chat_service.py # Main orchestration
│
├── frontend/
│   ├── index.html          # Chat UI
│   ├── app.js              # Frontend logic
│   ├── style.css           # Styling
│
├── data/                   # Data storage
│   └── chroma_db/          # Vector database
│
├── .venv/                  # Python virtual environment (auto-created)
├── setup.ps1               # Setup script (Windows PowerShell)
├── setup.sh                # Setup script (Linux/macOS)
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**: [Download here](https://www.python.org/)
- **Ollama**: [Download here](https://ollama.ai)
- **Modern Web Browser**: Chrome, Firefox, Safari, or Edge

### 1. Clone/Setup Project

```bash
cd "Project Jarvis"
```

### 2. Run Setup Script

**Windows (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\setup.ps1
```

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

### 3. Prepare Ollama Models

If not done automatically by setup script:

```bash
ollama pull llama3
ollama pull nomic-embed-text
```

### 4. Start Backend Server

After setup, in the same terminal:

```bash
python backend/app.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 5. Open Frontend

Open your browser to: **http://localhost:8000**

Start chatting! 💬

## 🔧 Manual Setup (If Setup Script Fails)

### 1. Create Virtual Environment

```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows:**
```cmd
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Create Data Directory

```bash
mkdir -p data/chroma_db
```

### 5. Run Backend

```bash
python backend/app.py
```

## 📖 Architecture

### Component Overview

```
┌─────────────────────────────────────────────┐
│         Frontend (HTML/CSS/JS)              │
│    - Chat UI                                │
│    - Message handling                       │
│    - Health monitoring                      │
└──────────────┬──────────────────────────────┘
               │ HTTP REST API
┌──────────────▼──────────────────────────────┐
│         FastAPI Backend                     │
│    - /api/chat (POST)                       │
│    - /api/health (GET)                      │
│    - /api/clear (POST)                      │
└──────────────┬──────────────────────────────┘
               │
    ┌──────────┼──────────────┬────────────────┐
    │          │              │                │
    ▼          ▼              ▼                ▼
┌────────┐ ┌────────────┐ ┌────────────┐ ┌──────────┐
│ LLM    │ │ Embeddings │ │ Vector DB  │ │ Memory   │
│ (llm) │ │ (embeddings)│ │ (chroma_db)│ │ (json)   │
└────────┘ └────────────┘ └────────────┘ └──────────┘
   ↓          ↓              ↓                 ↓
┌────────────────────────────────────────────────────┐
│              Ollama (Local)                        │
│  - llama3 (LLM)                                    │
│  - nomic-embed-text (Embeddings)                   │
└────────────────────────────────────────────────────┘
```

### Service Layer

Each service is standalone and replaceable:

- **`llm.py`**: LLM interactions via Ollama
- **`embeddings.py`**: Text embedding generation
- **`vector_store.py`**: ChromaDB operations
- **`memory.py`**: Conversation history and facts
- **`chat_service.py`**: Orchestration layer

## 🔌 API Endpoints

### Chat Endpoint
```
POST /api/chat

Request:
{
  "message": "Hello, how are you?",
  "system_prompt": null  // Optional
}

Response:
{
  "status": "success",
  "message": "I'm doing well, thank you!",
  "context_used": true,
  "num_context_docs": 2
}
```

### Health Check
```
GET /api/health

Response:
{
  "status": "healthy",
  "llm": true,
  "embeddings": true,
  "vector_store": true,
  "memory": true
}
```

### Clear Data
```
POST /api/clear

Response:
{
  "status": "success",
  "message": "All data cleared"
}
```

## 🛠️ Environment Configuration

Configure via environment variables:

```bash
export ENV=development              # development or production
export HOST=0.0.0.0                 # Server host
export PORT=8000                    # Server port
export OLLAMA_URL=http://localhost:11434  # Ollama server
export LLM_MODEL=llama3             # LLM model name
export EMBEDDING_MODEL=nomic-embed-text   # Embedding model
```

See [backend/config.py](backend/config.py) for all options.

## 📊 Storage

- **Vector Database**: `data/chroma_db/`
- **Memory/Conversations**: `data/memory.json`

All data is stored locally on your machine.

## 🐛 Troubleshooting

### Ollama is not running
**Error**: `ConnectionError: Cannot connect to Ollama at localhost:11434`

**Solution**:
1. Download and install Ollama: https://ollama.ai
2. Start Ollama (check your applications menu)
3. Verify it's running: `curl http://localhost:11434`

### No modules found after setup
**Error**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**:
Make sure virtual environment is activated:
- Windows: `.venv\Scripts\activate`
- Linux/macOS: `source .venv/bin/activate`

### Port 8000 already in use
**Error**: `Address already in use: ('0.0.0.0', 8000)`

**Solution**:
Change the port:
```bash
export PORT=8001  # Or any other free port
python backend/app.py
```

### Ollama models not ready
**Error**: `Error generating response from LLM: pull access denied`

**Solution**:
Pull models manually:
```bash
ollama pull llama3
ollama pull nomic-embed-text
```

### Virtual environment not working
**Solution**:
Recreate it:
```bash
rm -rf .venv  # Or: rmdir /s .venv (Windows)
python -m venv .venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/macOS
pip install -r backend/requirements.txt
```

## 📝 Logging

The application logs to console with timestamps. Filter by level:

View only errors:
```bash
python backend/app.py 2>&1 | grep ERROR
```

## 🔒 Security Notes

- All data is stored locally
- No telemetry or tracking
- No external API calls
- Ollama runs on `localhost:11434` only
- CORS is enabled for development (disable in production)

## 🚀 Production Deployment

For production:

1. Set `ENV=production` in environment
2. Disable CORS or configure specific origins
3. Use production ASGI server (Gunicorn/Uvicorn cluster)
4. Set up proper logging and monitoring
5. Use environment files for sensitive config

Example:
```bash
export ENV=production
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.app:app
```

## 📦 Dependencies

- **FastAPI**: Web framework
- **Uvicorn**: ASGI server
- **Ollama**: Local LLM integration
- **ChromaDB**: Vector database
- **Pydantic**: Data validation

See [backend/requirements.txt](backend/requirements.txt) for exact versions.

## 🤝 Contributing

This is a starter template. Feel free to:
- Add new services
- Customize the LLM model
- Extend the frontend
- Add new capabilities

## 📄 License

This project is provided as-is for local use.

## 🎓 Learning Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [LLMs Explained](https://www.deeplearning.ai/short-courses/large-language-models-semantic-search/)

---

**Happy Chatting!** 🚀

For issues or questions, check the troubleshooting section or consult the project structure.
