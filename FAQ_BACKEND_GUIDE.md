# FAQ-Focused Chatbot Backend - Complete Guide

## Overview

This is a **backend-only** AI chatbot solution optimized for answering Birdieffect Studios' website FAQs. The system uses **RAG (Retrieval Augmented Generation)** with ChromaDB vector database to provide accurate, context-aware responses.

## Architecture

### System Design

```
Client (Any HTTP Client)
    ↓ POST /chat
FastAPI Backend (Port 8000)
    ↓
Chatbot Engine (LangChain)
    ↓
├─→ Ollama LLM (Llama 3.2)
└─→ ChromaDB Vector Store (FAQ Index)
```

### Key Components

1. **FastAPI Backend** (`backend/main.py`)
   - RESTful API endpoints
   - Request validation
   - CORS middleware

2. **Chatbot Engine** (`backend/chatbot_engine.py`)
   - FAQ-optimized RAG pipeline
   - Conversation memory
   - MMR retrieval strategy
   - Intelligent fallbacks

3. **FAQ Knowledge Base** (`knowledge_base/faqs.txt`)
   - 20 comprehensive FAQs
   - Structured Q&A format
   - Covers all business aspects

4. **Vector Store** (ChromaDB)
   - FAQ embeddings (384-dim)
   - Semantic search
   - Persistent storage

## FAQ Knowledge Base

### Structure

The FAQ knowledge base covers:

1. **Company Overview** (3 FAQs)
   - What Birdieffect Studios does
   - Target clients
   - Process differentiation

2. **Project Scope & Deliverables** (4 FAQs)
   - Audit details
   - Revamp pricing
   - Ongoing support
   - Shopify redesigns

3. **AI & Technology** (3 FAQs)
   - AI features
   - AI vs human creativity
   - Results measurement

4. **Process & Collaboration** (3 FAQs)
   - Project timeline
   - Collaboration tools
   - Requirements to start

5. **Payments & Contracts** (3 FAQs)
   - Payment structure
   - Refund policy
   - International clients

6. **Compliance & Security** (2 FAQs)
   - Industry regulations
   - Data security

7. **Ongoing Relationship** (2 FAQs)
   - Post-project options
   - How to get started

### Location

```
knowledge_base/
└── faqs.txt    # Main FAQ knowledge base
```

## RAG Optimization

### Chunk Configuration

```python
# Optimized for FAQ structure
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,      # Smaller for precise FAQ matching
    chunk_overlap=150,   # Maintain context
    separators=["\n### ", "\n## ", "\n\n", "\n", " ", ""]
)
```

**Why these settings?**
- **800 chars**: Most FAQs fit in one chunk
- **150 overlap**: Prevents context loss
- **Custom separators**: Respects FAQ headers

### Retrieval Strategy

```python
# MMR (Maximum Marginal Relevance)
retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 4,          # Top 4 results
        "fetch_k": 10    # Consider 10 candidates
    }
)
```

**Why MMR?**
- Balances relevance and diversity
- Avoids redundant similar chunks
- Better coverage of FAQ topics

### Prompt Template

```python
template = """You are an AI assistant for Birdieffect Studios...

IMPORTANT GUIDELINES:
- Answer directly based on FAQ context
- Include specific pricing and timelines
- Be professional yet conversational
- Direct to hello@birdieffect.com for contact
- Acknowledge when info is not available

Use the following FAQ context: {context}
Previous conversation: {chat_history}
Current question: {question}
"""
```

## API Endpoints

### POST /chat

Send a message and get AI response.

**Request:**
```json
{
  "message": "What are your pricing options?",
  "conversation_id": "conv_123"  // optional
}
```

**Response:**
```json
{
  "response": "Our pricing structure:\n\n💰 Website & Messaging Audit: $2,000...",
  "conversation_id": "conv_123",
  "timestamp": "2025-10-29T20:00:00",
  "sources": ["FAQ chunk 1", "FAQ chunk 2"]
}
```

### GET /health

Check API and LLM status.

**Response:**
```json
{
  "status": "healthy",
  "llm_loaded": true
}
```

### GET /services

Get structured services information.

**Response:**
```json
{
  "services": [...],
  "industries": [...],
  "contact": {...},
  "payment_structure": {...}
}
```

### POST /reset

Reset conversation history.

**Query Parameter:**
- `conversation_id`: ID to reset

## Setup Instructions

### 1. Install Prerequisites

```bash
# Python 3.10+
python --version

# Ollama
ollama --version
```

### 2. Install Ollama Model

```bash
# Download Llama 3.2 (7B)
ollama pull llama3.2

# Start Ollama server
ollama serve
```

### 3. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend
python main.py
```

### 4. Test API

```bash
# Health check
curl http://localhost:8000/health

# Chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What services do you offer?"}'
```

## Testing FAQ Responses

### Test Queries

**Pricing:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How much does a full website revamp cost?"}'
```

**Services:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What AI features can you add to my website?"}'
```

**Timeline:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How long does a project take?"}'
```

**Contact:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How can I get started?"}'
```

## Customization

### Update FAQ Content

Edit `knowledge_base/faqs.txt`:

```bash
# 1. Update FAQ content
nano knowledge_base/faqs.txt

# 2. Delete vector store
rm -rf backend/chroma_db

# 3. Restart backend (rebuilds index)
cd backend
python main.py
```

### Adjust Retrieval Settings

Edit `backend/chatbot_engine.py`:

```python
# More results
search_kwargs={"k": 6, "fetch_k": 15}

# Fewer results (faster)
search_kwargs={"k": 2, "fetch_k": 5}
```

### Modify Prompt Template

Edit `backend/chatbot_engine.py`:

```python
def _create_prompt_template(self):
    template = """Your custom prompt here...
    
    Guidelines:
    - Custom guideline 1
    - Custom guideline 2
    
    Context: {context}
    History: {chat_history}
    Question: {question}
    """
```

### Change LLM Model

```bash
# Use smaller model (faster)
ollama pull llama3.2:3b

# Update chatbot_engine.py
model="llama3.2:3b"
```

## Integration Examples

### JavaScript/TypeScript

```typescript
async function askChatbot(message: string) {
  const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message })
  });
  
  const data = await response.json();
  return data.response;
}
```

### Python

```python
import requests

def ask_chatbot(message: str) -> str:
    response = requests.post(
        'http://localhost:8000/chat',
        json={'message': message}
    )
    return response.json()['response']
```

### cURL

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Your question here"}'
```

## Performance Optimization

### For Speed

1. **Use smaller model:**
   ```bash
   ollama pull llama3.2:3b
   ```

2. **Reduce retrieval:**
   ```python
   search_kwargs={"k": 2}
   ```

3. **Enable GPU:**
   - Ollama auto-detects GPU
   - Check: `nvidia-smi`

### For Quality

1. **Use larger model:**
   ```bash
   ollama pull llama3.2:13b
   ```

2. **Increase retrieval:**
   ```python
   search_kwargs={"k": 6, "fetch_k": 15}
   ```

3. **Lower temperature:**
   ```python
   temperature=0.5  # More focused
   ```

## Monitoring

### Logs

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Metrics

Track in production:
- Response time (target: <5s)
- FAQ coverage (% questions answered)
- Fallback rate (% using fallbacks)
- User satisfaction

### Health Checks

```bash
# Automated health check
while true; do
  curl http://localhost:8000/health
  sleep 60
done
```

## Troubleshooting

### Issue: Inaccurate Responses

**Solution:**
1. Update FAQ content
2. Increase retrieval count (`k=6`)
3. Lower temperature (`0.5`)
4. Add more specific FAQs

### Issue: Slow Responses

**Solution:**
1. Use smaller model (`llama3.2:3b`)
2. Reduce retrieval count (`k=2`)
3. Enable GPU
4. Cache common queries

### Issue: "Cannot connect to Ollama"

**Solution:**
```bash
# Start Ollama
ollama serve

# Check port
curl http://localhost:11434/api/tags
```

### Issue: Out of Memory

**Solution:**
```bash
# Use quantized model
ollama pull llama3.2:7b-q4_0

# Or use smaller model
ollama pull llama3.2:3b
```

## Production Deployment

### Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .
COPY knowledge_base/ ../knowledge_base/

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

```env
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=llama3.2
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://yourdomain.com
```

### Scaling

**Horizontal:**
- Multiple backend instances
- Load balancer (Nginx)
- Shared ChromaDB

**Vertical:**
- More CPU/RAM
- Add GPU
- Faster storage

## FAQ Coverage

The system covers these FAQ categories:

✅ Company overview and differentiation  
✅ Services and pricing  
✅ Project scope and deliverables  
✅ AI features and technology  
✅ Process and timeline  
✅ Collaboration tools  
✅ Payment structure  
✅ Refund policy  
✅ International support  
✅ Compliance and security  
✅ Post-project options  
✅ Contact information  

## Next Steps

1. **Test locally** - Run setup and test API
2. **Customize FAQs** - Update with your content
3. **Integrate** - Connect to your frontend
4. **Monitor** - Track performance metrics
5. **Optimize** - Tune based on usage
6. **Deploy** - Move to production

## Support

- **Documentation**: Check README.md and ARCHITECTURE.md
- **Ollama**: https://ollama.ai/docs
- **LangChain**: https://python.langchain.com
- **FastAPI**: https://fastapi.tiangolo.com

---

**Backend-only, FAQ-focused, production-ready! 🚀**
