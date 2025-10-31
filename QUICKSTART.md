# Quick Start Guide

Get your Birdieffect Studios AI Chatbot running in 10 minutes!

## Prerequisites Check

Before starting, ensure you have:

- [ ] Python 3.10 or higher
- [ ] Node.js 18 or higher  
- [ ] 8GB+ RAM (for LLM)
- [ ] 10GB+ free disk space

## Step 1: Install Ollama (5 minutes)

### Windows
1. Download from https://ollama.ai/download/windows
2. Run the installer
3. Verify installation:
   ```powershell
   ollama --version
   ```

### Mac
```bash
brew install ollama
```

### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

## Step 2: Download LLM Model (3 minutes)

```bash
# Download Llama 3.2 (7B model, ~4GB)
ollama pull llama3.2

# Verify the model
ollama list
```

**Alternative smaller models** (if you have limited resources):
```bash
# 3B model (~2GB)
ollama pull llama3.2:3b

# 1B model (~1GB)
ollama pull llama3.2:1b
```

## Step 3: Start Ollama Server

Open a **new terminal** and run:

```bash
ollama serve
```

Keep this terminal open! You should see:
```
Ollama is running on http://localhost:11434
```

## Step 4: Setup Backend (2 minutes)

Open a **new terminal**:

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
✓ LLM initialized successfully
✓ Vector store initialized successfully
```

## Step 5: Setup Frontend (Optional - 2 minutes)

If you want to test the UI:

Open a **new terminal**:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

You should see:
```
VITE ready in 500 ms
➜  Local:   http://localhost:3000/
```

## Step 6: Test the Chatbot

### Option A: Test via API (Recommended for backend focus)

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What services do you offer?"}'
```

### Option B: Test via UI

1. Open http://localhost:3000 in your browser
2. Click the chat button
3. Ask: "What services do you offer?"

## Troubleshooting

### Issue: "Cannot connect to Ollama"

**Solution**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not, start it:
ollama serve
```

### Issue: "Module not found" errors

**Solution**:
```bash
# Ensure virtual environment is activated
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Out of memory" when loading model

**Solution**:
```bash
# Use smaller model
ollama pull llama3.2:3b

# Update backend/chatbot_engine.py:
# Change model="llama3.2" to model="llama3.2:3b"
```

### Issue: ChromaDB errors

**Solution**:
```bash
# Delete and rebuild vector store
rm -rf backend/chroma_db
# Restart backend - it will rebuild automatically
```

## What's Running?

After successful setup, you should have **3 terminals** running:

1. **Terminal 1**: Ollama server (port 11434)
2. **Terminal 2**: Backend API (port 8000)
3. **Terminal 3**: Frontend dev server (port 3000) - optional

## Next Steps

### 1. Customize the Chatbot

Edit `backend/chatbot_engine.py` to customize:
- Prompt template
- Temperature (creativity)
- Number of retrieved documents

### 2. Update Business Knowledge

Replace `Birdieffect Studios.txt` with your own business information.

### 3. Test Different Queries

Try asking:
- "What is your pricing?"
- "Tell me about AI solutions"
- "How do I get started?"
- "What industries do you serve?"

### 4. Monitor Performance

Check response times and adjust:
- Model size (3b vs 7b)
- Temperature
- Chunk size for RAG

## Production Deployment

See `DEPLOYMENT.md` for:
- Docker deployment
- Cloud hosting options
- Performance optimization
- Security hardening

## Architecture Overview

```
User Browser
    ↓
Frontend (React) - Port 3000
    ↓ HTTP/REST
Backend (FastAPI) - Port 8000
    ↓
Chatbot Engine (LangChain)
    ↓
├─→ Ollama (LLM) - Port 11434
└─→ ChromaDB (Vector Store)
```

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `POST /chat` - Send message
- `POST /reset` - Reset conversation
- `GET /services` - Get services info

## Configuration

### Backend (.env)
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
API_HOST=0.0.0.0
API_PORT=8000
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

## Performance Tips

1. **Use GPU if available**: Ollama automatically uses GPU
2. **Adjust model size**: Smaller = faster, larger = better quality
3. **Cache responses**: Implement caching for common queries
4. **Monitor resources**: Watch CPU/RAM usage

## Common Commands

```bash
# Check Ollama models
ollama list

# Remove a model
ollama rm llama3.2

# View Ollama logs
ollama logs

# Stop all services
# Ctrl+C in each terminal

# Restart backend only
cd backend
python main.py
```

## Getting Help

1. Check `README.md` for detailed documentation
2. Check `ARCHITECTURE.md` for system design
3. Review `TROUBLESHOOTING.md` for common issues
4. Check Ollama docs: https://ollama.ai/docs

## Success Checklist

- [ ] Ollama installed and running
- [ ] Llama 3.2 model downloaded
- [ ] Backend running without errors
- [ ] Can curl `/health` endpoint successfully
- [ ] Can send chat message via API
- [ ] Receiving intelligent responses

**Congratulations! Your AI chatbot is ready! 🎉**

---

**Time to first response**: ~10 minutes
**Cost**: $0 (fully open-source)
**Privacy**: 100% local, no external API calls
