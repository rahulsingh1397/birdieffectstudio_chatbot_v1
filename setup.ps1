# Birdieffect Studios AI Chatbot - Windows Setup Script
# Run this script in PowerShell as Administrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Birdieffect Studios AI Chatbot Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "⚠️  Please run this script as Administrator" -ForegroundColor Yellow
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# Function to check if command exists
function Test-Command($command) {
    try {
        if (Get-Command $command -ErrorAction Stop) {
            return $true
        }
    }
    catch {
        return $false
    }
}

# Step 1: Check Python
Write-Host "Step 1: Checking Python installation..." -ForegroundColor Green
if (Test-Command python) {
    $pythonVersion = python --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found" -ForegroundColor Red
    Write-Host "Please install Python 3.10+ from https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Step 2: Check Node.js (optional for frontend)
Write-Host ""
Write-Host "Step 2: Checking Node.js installation (optional)..." -ForegroundColor Green
if (Test-Command node) {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} else {
    Write-Host "⚠️  Node.js not found (optional for frontend)" -ForegroundColor Yellow
    Write-Host "Install from https://nodejs.org/ if you want to run the frontend" -ForegroundColor Yellow
}

# Step 3: Check Ollama
Write-Host ""
Write-Host "Step 3: Checking Ollama installation..." -ForegroundColor Green
if (Test-Command ollama) {
    $ollamaVersion = ollama --version
    Write-Host "✓ Ollama found: $ollamaVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Ollama not found" -ForegroundColor Red
    Write-Host "Please install Ollama from https://ollama.ai/download/windows" -ForegroundColor Yellow
    Write-Host "After installation, run this script again" -ForegroundColor Yellow
    exit 1
}

# Step 4: Pull Llama model
Write-Host ""
Write-Host "Step 4: Downloading Llama 3.2 model..." -ForegroundColor Green
Write-Host "This may take a few minutes (downloading ~4GB)..." -ForegroundColor Yellow

$ollamaList = ollama list 2>&1
if ($ollamaList -match "llama3.2") {
    Write-Host "✓ Llama 3.2 model already installed" -ForegroundColor Green
} else {
    Write-Host "Downloading Llama 3.2..." -ForegroundColor Yellow
    ollama pull llama3.2
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Llama 3.2 model downloaded successfully" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to download model" -ForegroundColor Red
        exit 1
    }
}

# Step 5: Setup backend
Write-Host ""
Write-Host "Step 5: Setting up backend..." -ForegroundColor Green

Set-Location backend

# Create virtual environment
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists" -ForegroundColor Yellow
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Backend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created" -ForegroundColor Green
}

Set-Location ..

# Step 6: Setup frontend (optional)
Write-Host ""
Write-Host "Step 6: Setting up frontend (optional)..." -ForegroundColor Green

if (Test-Command npm) {
    $setupFrontend = Read-Host "Do you want to setup the frontend? (y/n)"
    
    if ($setupFrontend -eq "y" -or $setupFrontend -eq "Y") {
        Set-Location frontend
        
        Write-Host "Installing Node dependencies..." -ForegroundColor Yellow
        npm install
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green
        } else {
            Write-Host "✗ Failed to install frontend dependencies" -ForegroundColor Red
        }
        
        Set-Location ..
    }
} else {
    Write-Host "⚠️  Skipping frontend setup (Node.js not installed)" -ForegroundColor Yellow
}

# Step 7: Create startup scripts
Write-Host ""
Write-Host "Step 7: Creating startup scripts..." -ForegroundColor Green

# Backend startup script
$backendScript = @"
@echo off
echo Starting Birdieffect Studios AI Chatbot Backend...
cd backend
call venv\Scripts\activate.bat
python main.py
pause
"@

Set-Content -Path "start-backend.bat" -Value $backendScript
Write-Host "✓ Created start-backend.bat" -ForegroundColor Green

# Ollama startup script
$ollamaScript = @"
@echo off
echo Starting Ollama server...
ollama serve
pause
"@

Set-Content -Path "start-ollama.bat" -Value $ollamaScript
Write-Host "✓ Created start-ollama.bat" -ForegroundColor Green

# Frontend startup script (if Node.js is installed)
if (Test-Command npm) {
    $frontendScript = @"
@echo off
echo Starting Birdieffect Studios AI Chatbot Frontend...
cd frontend
npm run dev
pause
"@
    
    Set-Content -Path "start-frontend.bat" -Value $frontendScript
    Write-Host "✓ Created start-frontend.bat" -ForegroundColor Green
}

# All-in-one startup script
$startAllScript = @"
@echo off
echo Starting Birdieffect Studios AI Chatbot...
echo.
echo Starting Ollama server...
start "Ollama Server" cmd /k start-ollama.bat
timeout /t 5 /nobreak > nul

echo Starting Backend API...
start "Backend API" cmd /k start-backend.bat
timeout /t 5 /nobreak > nul

if exist start-frontend.bat (
    echo Starting Frontend...
    start "Frontend" cmd /k start-frontend.bat
)

echo.
echo ========================================
echo All services started!
echo ========================================
echo.
echo Ollama: http://localhost:11434
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Press any key to stop all services...
pause > nul

taskkill /FI "WindowTitle eq Ollama Server*" /T /F
taskkill /FI "WindowTitle eq Backend API*" /T /F
taskkill /FI "WindowTitle eq Frontend*" /T /F
"@

Set-Content -Path "start-all.bat" -Value $startAllScript
Write-Host "✓ Created start-all.bat" -ForegroundColor Green

# Step 8: Test installation
Write-Host ""
Write-Host "Step 8: Testing installation..." -ForegroundColor Green

Write-Host "Starting Ollama server for testing..." -ForegroundColor Yellow
Start-Process -FilePath "ollama" -ArgumentList "serve" -NoNewWindow -PassThru | Out-Null
Start-Sleep -Seconds 3

Write-Host "Testing Ollama connection..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "✓ Ollama server is running" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Could not connect to Ollama (this is okay, start it manually)" -ForegroundColor Yellow
}

# Final summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "✓ Python installed and configured" -ForegroundColor Green
Write-Host "✓ Ollama installed with Llama 3.2" -ForegroundColor Green
Write-Host "✓ Backend dependencies installed" -ForegroundColor Green
if (Test-Command npm) {
    Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green
}
Write-Host "✓ Startup scripts created" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Double-click 'start-all.bat' to start all services" -ForegroundColor White
Write-Host "   OR start services individually:" -ForegroundColor White
Write-Host "   - start-ollama.bat (start first)" -ForegroundColor White
Write-Host "   - start-backend.bat (start second)" -ForegroundColor White
Write-Host "   - start-frontend.bat (optional)" -ForegroundColor White
Write-Host ""
Write-Host "2. Test the API:" -ForegroundColor White
Write-Host '   curl http://localhost:8000/health' -ForegroundColor Gray
Write-Host ""
Write-Host "3. Open frontend (if installed):" -ForegroundColor White
Write-Host "   http://localhost:3000" -ForegroundColor Gray
Write-Host ""
Write-Host "Documentation:" -ForegroundColor Yellow
Write-Host "- README.md - Main documentation" -ForegroundColor White
Write-Host "- QUICKSTART.md - Quick start guide" -ForegroundColor White
Write-Host "- ARCHITECTURE.md - System architecture" -ForegroundColor White
Write-Host "- DEPLOYMENT.md - Production deployment" -ForegroundColor White
Write-Host ""
Write-Host "Need help? Check the documentation or visit:" -ForegroundColor Yellow
Write-Host "- Ollama: https://ollama.ai/docs" -ForegroundColor White
Write-Host "- LangChain: https://python.langchain.com" -ForegroundColor White
Write-Host "- FastAPI: https://fastapi.tiangolo.com" -ForegroundColor White
Write-Host ""
Write-Host "Happy chatting! 🎉" -ForegroundColor Cyan
