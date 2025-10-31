# Birdieffect Studios - FAQ-Focused AI Chatbot Backend

A production-ready, open-source LLM chatbot backend optimized for answering website FAQs. Built with RAG (Retrieval Augmented Generation) using ChromaDB vector database for accurate, context-aware responses about Birdieffect Studios' services, pricing, and processes.

## 🏗️ Architecture Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Client Applications                        │
│  Any HTTP client (cURL, Postman, Web/Mobile Apps)          │
└─────────────────┬───────────────────────────────────────────┘
                  │ HTTP/REST API
┌─────────────────▼───────────────────────────────────────────┐
│                      Backend API Layer                       │
│  FastAPI (Python) - High-performance async API              │
│  - RESTful endpoints (/chat, /health, /services)           │
│  - CORS middleware for cross-origin requests               │
│  - Request validation with Pydantic                         │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│              FAQ-Optimized Chatbot Engine                    │
│  LangChain + Ollama Integration                             │
│  - FAQ-focused prompt templates                             │
│  - Conversation memory management                           │
│  - MMR retrieval for diverse results                        │
│  - Intelligent fallback responses                           │
└─────────────────┬───────────────────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌──────▼──────────┐
│  LLM Engine    │  │  Vector Store   │
│  Ollama        │  │  ChromaDB       │
│  (Llama 3.2)   │  │  + FAQ Index    │
│  - Local       │  │  - RAG Pipeline │
│  - Zero cost   │  │  - Semantic     │
│  - Private     │  │    Search       │
└────────────────┘  └─────────────────┘
```

### Technology Stack

#### Backend (Core Focus)
- **Framework**: FastAPI 0.104+ (High-performance async Python web framework)
- **LLM Orchestration**: LangChain (Framework for LLM applications)
- **LLM Model**: Llama 3.2 via Ollama (Open-source, runs locally)
- **Vector Database**: ChromaDB (FAQ embeddings storage for RAG)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2 (384 dimensions)
- **Validation**: Pydantic v2
- **Retrieval**: MMR (Maximum Marginal Relevance) for diverse results

#### Infrastructure
- **LLM Runtime**: Ollama (Local LLM server)
- **Python**: 3.10+
- **Node.js**: 18+

## 🎯 Key Features

### 1. **FAQ-Optimized RAG System**
- Specialized FAQ knowledge base (`knowledge_base/faqs.txt`)
- ChromaDB vector store with 20 comprehensive FAQs
- Semantic search optimized for question-answer pairs
- Smaller chunk size (800 chars) for precise FAQ matching
- MMR retrieval for diverse, relevant results

### 2. **Open-Source LLM Integration**
- Uses Llama 3.2 (7B parameters) via Ollama
- Runs completely locally - zero API costs
- 100% privacy - data never leaves your server
- Customizable prompt templates for FAQ responses

### 3. **Conversation Management**
- Multi-conversation support with unique IDs
- Conversation history and context retention
- Memory management per conversation
- Reset and clear conversation capabilities

### 4. **High-Performance API**
- Async FastAPI for concurrent requests
- CORS enabled for cross-origin requests
- Request/response validation
- Health check endpoints

### 5. **Fallback Responses**
- Intelligent fallback when LLM unavailable
- Pre-configured responses for common queries
- Graceful degradation

## 📁 Project Structure

```
Birdieffect_Chatbot/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── chatbot_engine.py       # Core chatbot logic with LangChain
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   └── chroma_db/             # Vector database storage (auto-created)
│
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── ChatWidget.tsx # Main chat interface
│   │   │   ├── Hero.tsx       # Landing page hero
│   │   │   └── Services.tsx   # Services showcase
│   │   ├── services/
│   │   │   └── api.ts         # API client
│   │   ├── lib/
│   │   │   └── utils.ts       # Utility functions
│   │   ├── App.tsx            # Main app component
│   │   ├── main.tsx           # React entry point
│   │   └── index.css          # Global styles
│   ├── package.json           # Node dependencies
│   ├── vite.config.ts         # Vite configuration
│   ├── tailwind.config.js     # TailwindCSS config
│   └── tsconfig.json          # TypeScript config
│
├── Birdieffect Studios.docx   # Business information source
├── Birdieffect Studios.txt    # Extracted knowledge base
└── README.md                  # This file
```

## 🚀 Setup Instructions

### Prerequisites

1. **Python 3.10+**
   ```bash
   python --version
   ```

2. **Node.js 18+**
   ```bash
   node --version
   ```

3. **Ollama** (for local LLM)
   - Download from: https://ollama.ai
   - Install and verify:
   ```bash
   ollama --version
   ```

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download Llama 3.2 model**
   ```bash
   ollama pull llama3.2
   ```

5. **Create environment file**
   ```bash
   cp .env.example .env
   ```

6. **Start Ollama server** (in separate terminal)
   ```bash
   ollama serve
   ```

7. **Run the backend**
   ```bash
   python main.py
   ```
   
   Backend will be available at: `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```
   
   Frontend will be available at: `http://localhost:3000`

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env`:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# CORS Origins
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Frontend Configuration

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

## 📡 API Endpoints

### Health Check
```http
GET /health
```
Returns API and LLM status.

### Chat
```http
POST /chat
Content-Type: application/json

{
  "message": "What services do you offer?",
  "conversation_id": "conv_123456" // optional
}
```

Response:
```json
{
  "response": "Birdieffect Studios offers...",
  "conversation_id": "conv_123456",
  "timestamp": "2025-10-29T20:00:00",
  "sources": ["..."]
}
```

### Reset Conversation
```http
POST /reset?conversation_id=conv_123456
```

### Get Services
```http
GET /services
```

## 🎨 Customization

### 1. Update Business Knowledge

Replace or update `Birdieffect Studios.txt` with your business information. The chatbot will automatically use this for RAG.

### 2. Modify Prompt Template

Edit `backend/chatbot_engine.py`:

```python
def _create_prompt_template(self) -> PromptTemplate:
    template = """You are an AI assistant for [YOUR COMPANY]...
    """
```

### 3. Adjust LLM Parameters

In `chatbot_engine.py`:

```python
self.llm = Ollama(
    model="llama3.2",
    temperature=0.7,  # Adjust creativity (0.0-1.0)
    base_url="http://localhost:11434"
)
```

### 4. Change Embedding Model

In `chatbot_engine.py`:

```python
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"  # Change model
)
```

## 🔍 RAG (Retrieval Augmented Generation)

The chatbot uses RAG to provide accurate, context-aware responses:

1. **Document Loading**: Business info loaded from `Birdieffect Studios.txt`
2. **Chunking**: Text split into 1000-character chunks with 200-char overlap
3. **Embedding**: Each chunk converted to vector embeddings
4. **Storage**: Vectors stored in ChromaDB
5. **Retrieval**: Top 3 relevant chunks retrieved for each query
6. **Generation**: LLM generates response using retrieved context

### Adding New Knowledge

Simply update `Birdieffect Studios.txt` and restart the backend. The vector store will rebuild automatically.

## 🚢 Deployment

### Production Considerations

1. **Backend Deployment**
   - Use Gunicorn/Uvicorn with multiple workers
   - Set up reverse proxy (Nginx)
   - Configure SSL/TLS
   - Use production-grade database for conversation history

2. **Frontend Deployment**
   - Build for production: `npm run build`
   - Deploy to CDN (Netlify, Vercel, Cloudflare Pages)
   - Update API URL in environment variables

3. **LLM Hosting**
   - Ensure sufficient GPU/CPU resources
   - Consider using quantized models for lower memory
   - Monitor performance and response times

### Docker Deployment (Optional)

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📊 Performance Optimization

### Backend Optimization

1. **Model Selection**
   - Llama 3.2 (7B): Good balance of quality and speed
   - Llama 3.2 (3B): Faster, lower resource usage
   - Llama 3.2 (1B): Fastest, minimal resources

2. **Quantization**
   ```bash
   # Use quantized models for faster inference
   ollama pull llama3.2:7b-q4_0
   ```

3. **Caching**
   - Implement response caching for common queries
   - Cache embeddings to avoid recomputation

### Frontend Optimization

1. **Code Splitting**: Already configured with Vite
2. **Lazy Loading**: Load chat widget on demand
3. **Debouncing**: Prevent excessive API calls

## 🐛 Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve
```

### ChromaDB Errors

```bash
# Delete and rebuild vector store
rm -rf backend/chroma_db
# Restart backend to rebuild
```

### CORS Errors

Update `backend/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📈 Monitoring & Analytics

### Key Metrics to Track

1. **Response Time**: Average time per query
2. **LLM Availability**: Uptime of Ollama service
3. **Conversation Length**: Average messages per conversation
4. **User Satisfaction**: Track positive/negative feedback
5. **Common Queries**: Identify frequently asked questions

### Logging

Add logging in `backend/main.py`:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/chat")
async def chat(message: ChatMessage):
    logger.info(f"Received message: {message.message}")
    # ... rest of code
```

## 🔐 Security Considerations

1. **API Rate Limiting**: Implement rate limiting to prevent abuse
2. **Input Validation**: Already handled by Pydantic
3. **CORS**: Configure allowed origins properly
4. **Environment Variables**: Never commit `.env` files
5. **Data Privacy**: Business data stays local with Ollama

## 📚 Additional Resources

- **Ollama Documentation**: https://ollama.ai/docs
- **LangChain Documentation**: https://python.langchain.com
- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **ChromaDB Documentation**: https://docs.trychroma.com

## 🤝 Support

For issues or questions:
1. Check troubleshooting section
2. Review Ollama and LangChain docs
3. Ensure all dependencies are correctly installed

## 📝 License

This project is designed for Birdieffect Studios. Modify and deploy as needed.

---

**Built with ❤️ using Open-Source Technologies**
