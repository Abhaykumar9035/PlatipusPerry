# Advanced Configuration Guide

## Environment Variables

The backend reads configuration from environment variables. If not set, defaults are used.

### Core Configuration

```bash
# Environment mode
export ENV=development              # Options: development, production

# Server settings
export HOST=0.0.0.0                # Server bind address
export PORT=8000                    # Server port
```

### Ollama Configuration

```bash
# Ollama server location
export OLLAMA_URL=http://localhost:11434

# Models (must be pulled first with: ollama pull <model>)
export LLM_MODEL=llama3
export EMBEDDING_MODEL=nomic-embed-text
```

### Storage Paths

```bash
# These are auto-configured but can be overridden
export DB_PATH=./data/chroma_db
export MEMORY_FILE=./data/memory.json
```

## Setup Steps for Different Scenarios

### Scenario 1: Same Machine (Default)

1. Install Ollama locally
2. Run: `ollama serve`
3. In another terminal: `python backend/app.py`

### Scenario 2: Ollama on Different Machine

1. On Ollama machine: `ollama serve 0.0.0.0:11434`
2. On backend machine:
   ```bash
   export OLLAMA_URL=http://192.168.1.100:11434
   python backend/app.py
   ```

### Scenario 3: Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY backend requirements.txt ./
RUN pip install -r requirements.txt

ENV OLLAMA_URL=http://ollama:11434
ENV ENV=production

CMD ["python", "backend/app.py"]
```

### Scenario 4: Production with Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with multiple workers
gunicorn -w 4 -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  backend.app:app
```

## Customizing Components

### Using a Different LLM Model

1. Pull the model:
   ```bash
   ollama pull mistral
   ```

2. Set environment:
   ```bash
   export LLM_MODEL=mistral
   python backend/app.py
   ```

### Using a Different Embedding Model

1. Pull the model:
   ```bash
   ollama pull all-minilm
   ```

2. Set environment:
   ```bash
   export EMBEDDING_MODEL=all-minilm
   python backend/app.py
   ```

### Replacing ChromaDB with Another Vector Store

Edit [backend/services/vector_store.py](backend/services/vector_store.py):

```python
# Current: ChromaDB
from chromadb import Client

# Alternative: Pinecone (cloud), Weaviate, Milvus, etc.
from pinecone import Pinecone
```

The interface is the same:
- `add_documents(documents, metadatas, ids)`
- `query(query_text, n_results)`
- `delete_all()`

### Replacing Memory Storage

Edit [backend/services/memory.py](backend/services/memory.py):

Current: JSON file
Alternative options:
- SQLite database
- PostgreSQL
- Redis
- MongoDB

## Performance Tuning

### For Faster Responses

1. Use a lighter LLM:
   ```bash
   ollama pull neural-chat    # Smaller than llama3
   export LLM_MODEL=neural-chat
   ```

2. Increase context limit (in prompt construction):
   Edit [backend/services/chat_service.py](backend/services/chat_service.py)

### For Better Accuracy

1. Use a larger model (if hardware allows):
   ```bash
   ollama pull yarxiv          # Larger model
   export LLM_MODEL=yarxiv
   ```

2. Increase number of context documents:
   Edit chat_service.py: `n_results` parameter

## Security Considerations

### For Local Use Only
Currently safe - no external connections

### For Multi-user Access
1. Add authentication to routes in [backend/routes.py](backend/routes.py)
2. Use HTTPS (nginx reverse proxy)
3. Restrict allowed origins in CORS middleware

Example:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)
```

### For Production Deployment
1. Set `ENV=production`
2. Disable debug mode
3. Use environment variables for all secrets
4. Set up proper logging and monitoring
5. Use a reverse proxy (nginx/Apache)
6. Enable HTTPS
7. Restrict network access to Ollama

## Monitoring and Debugging

### View Logs
```bash
python backend/app.py  # Logs to stdout
```

### Filter Logs
```bash
python backend/app.py 2>&1 | grep ERROR
python backend/app.py 2>&1 | grep WARNING
```

### Health Check
```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "llm": true,
  "embeddings": true,
  "vector_store": true,
  "memory": true
}
```

### Check Vector Store Content
```python
from backend.services.vector_store import VectorStoreService

service = VectorStoreService()
collection = service.get_or_create_collection()
items = collection.get()
print(f"Total documents: {len(items['ids'])}")
```

## Troubleshooting Advanced Issues

### OOM (Out of Memory) Errors
1. Reduce model size
2. Reduce context window
3. Add RAM to your system

### Slow Embeddings
1. Use faster embedding model
2. Reduce batch size
3. Check Ollama memory usage

### Vector Store Growing Too Large
1. Clear old data: `curl -X POST http://localhost:8000/api/clear`
2. Implement data retention policy
3. Archive old conversations

## Performance Monitoring

### Track Response Time
Add timing to routes in [backend/routes.py](backend/routes.py):

```python
import time

@router.post("/chat")
async def chat(request: ChatRequest):
    start = time.time()
    result = chat_service.chat(request.message)
    elapsed = time.time() - start
    logger.info(f"Response time: {elapsed:.2f}s")
    return result
```

---

For more details, see the main README.md and inline code documentation.
