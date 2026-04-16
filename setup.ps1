# ========================================================
# Local Chatbot Setup Script (Windows - Safe Version)
# ========================================================

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Local Chatbot Setup - Windows" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# -------------------------------
# Check Python
# -------------------------------
Write-Host "Checking for Python..." -ForegroundColor Yellow

try {
    $pythonCheck = python --version 2>&1
    if ($pythonCheck -match "Python") {
        Write-Host "[OK] $pythonCheck found" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "[ERROR] Python not found. Install Python 3.9+" -ForegroundColor Red
    exit 1
}

Write-Host ""

# -------------------------------
# Create Virtual Environment
# -------------------------------
Write-Host "Creating virtual environment..." -ForegroundColor Yellow

if (Test-Path ".\.venv") {
    Write-Host "[INFO] Virtual environment already exists" -ForegroundColor Cyan
} else {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
    Write-Host "[OK] Virtual environment created" -ForegroundColor Green
}

Write-Host ""

# -------------------------------
# Activate Virtual Environment
# -------------------------------
Write-Host "Activating virtual environment..." -ForegroundColor Yellow

try {
    & ".\.venv\Scripts\Activate.ps1"
    Write-Host "[OK] Virtual environment activated" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Failed to activate virtual environment" -ForegroundColor Red
    exit 1
}

Write-Host ""

# -------------------------------
# Upgrade pip
# -------------------------------
Write-Host "Upgrading pip..." -ForegroundColor Yellow

python -m pip install --upgrade pip

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] pip upgraded" -ForegroundColor Green
} else {
    Write-Host "[WARN] pip upgrade failed (continuing...)" -ForegroundColor Yellow
}

Write-Host ""

# -------------------------------
# Install Dependencies
# -------------------------------
Write-Host "Installing dependencies..." -ForegroundColor Yellow

pip install -r backend/requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Dependency installation failed" -ForegroundColor Red
    exit 1
}

Write-Host ""

# -------------------------------
# Create Data Directories
# -------------------------------
Write-Host "Creating data directories..." -ForegroundColor Yellow

$dataDir = "data"
$chromaDir = "data\chroma_db"

if (-not (Test-Path $dataDir)) {
    New-Item -ItemType Directory -Path $dataDir | Out-Null
}

if (-not (Test-Path $chromaDir)) {
    New-Item -ItemType Directory -Path $chromaDir | Out-Null
}

Write-Host "[OK] Data directories ready" -ForegroundColor Green
Write-Host ""

# -------------------------------
# Check Ollama
# -------------------------------
Write-Host "Checking Ollama..." -ForegroundColor Yellow

$ollamaRunning = $false

try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434" -UseBasicParsing -TimeoutSec 2
    if ($response.StatusCode -eq 200) {
        $ollamaRunning = $true
    }
} catch {
    $ollamaRunning = $false
}

if ($ollamaRunning) {
    Write-Host "[OK] Ollama is running" -ForegroundColor Green

    Write-Host "Pulling models..." -ForegroundColor Yellow

    ollama pull llama3
    ollama pull nomic-embed-text

    Write-Host "[OK] Models ready" -ForegroundColor Green
} else {
    Write-Host "[WARN] Ollama not running" -ForegroundColor Yellow
    Write-Host "Start Ollama and run:" -ForegroundColor Cyan
    Write-Host "  ollama pull llama3"
    Write-Host "  ollama pull nomic-embed-text"
}

Write-Host ""

# -------------------------------
# Final Instructions
# -------------------------------
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Setup Complete!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Start backend:" -ForegroundColor White
Write-Host "   python backend/app.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Open frontend:" -ForegroundColor White
Write-Host "   http://localhost:8000" -ForegroundColor Cyan
Write-Host ""

Write-Host "[DONE] Environment is ready!" -ForegroundColor Green