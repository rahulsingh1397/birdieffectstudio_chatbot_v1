# Getting Started with Birdieffect Studios AI Chatbot

Welcome! This guide will help you understand and deploy your AI chatbot solution.

## 📋 What You Have

A complete, production-ready AI chatbot system with:

- ✅ **Open-source LLM** (Llama 3.2 via Ollama)
- ✅ **FastAPI backend** with RAG capabilities
- ✅ **Modern React frontend** with beautiful UI
- ✅ **Complete documentation** and deployment guides
- ✅ **Zero API costs** - runs completely locally

## 🎯 Choose Your Path

### Path 1: Quick Test (10 minutes)
**Goal**: Get the chatbot running locally to test it

1. Run the setup script:
   ```powershell
   .\setup.ps1
   ```

2. Start all services:
   ```batch
   start-all.bat
   ```

3. Test the API:
   ```bash
   curl http://localhost:8000/health
   ```

**Best for**: Testing, development, proof of concept

---

### Path 2: Backend Focus (30 minutes)
**Goal**: Understand and customize the backend architecture

1. **Read documentation**:
   - `ARCHITECTURE.md` - System design
   - `ARCHITECTURE_DIAGRAMS.md` - Visual diagrams

2. **Explore code**:
   - `backend/main.py` - API endpoints
   - `backend/chatbot_engine.py` - Core logic

3. **Customize**:
   - Update `Birdieffect Studios.txt` with your content
   - Modify prompt template
   - Adjust RAG parameters

4. **Test**:
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python main.py
   ```

**Best for**: Developers, system architects, backend engineers

---

### Path 3: Production Deployment (2-4 hours)
**Goal**: Deploy to production with monitoring and scaling

1. **Read deployment guide**:
   - `DEPLOYMENT.md` - Complete deployment instructions

2. **Choose deployment method**:
   - Docker (recommended)
   - Cloud VM (AWS/GCP/Azure)
   - Kubernetes (for scale)

3. **Setup monitoring**:
   - Health checks
   - Logging
   - Metrics (Prometheus/Grafana)

4. **Configure security**:
   - SSL/HTTPS
   - Rate limiting
   - Firewall rules

**Best for**: DevOps, production deployment, scaling

---

## 📚 Documentation Guide

### Start Here
1. **README.md** - Overview and setup instructions
2. **QUICKSTART.md** - 10-minute quick start
3. **PROJECT_SUMMARY.md** - Executive summary

### Deep Dive
4. **ARCHITECTURE.md** - System architecture details
5. **ARCHITECTURE_DIAGRAMS.md** - Visual diagrams and flows
6. **DEPLOYMENT.md** - Production deployment guide

### Reference
- `backend/` - Backend code with inline comments
- `frontend/` - Frontend code with TypeScript types
- `.env.example` - Configuration options

## 🔧 Key Files to Understand

### Backend Core

**`backend/main.py`** (100 lines)
- FastAPI application
- API endpoints
- CORS configuration
- Request/response handling

**`backend/chatbot_engine.py`** (300 lines)
- LangChain integration
- Ollama LLM setup
- ChromaDB vector store
- RAG pipeline
- Conversation memory
- Fallback responses

**`backend/requirements.txt`**
- Python dependencies
- Version specifications

### Frontend Core

**`frontend/src/App.tsx`**
- Main application component
- Chat widget integration

**`frontend/src/components/ChatWidget.tsx`**
- Chat interface
- Message handling
- API communication

**`frontend/src/services/api.ts`**
- API client
- HTTP requests

### Configuration

**`backend/.env.example`**
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
API_HOST=0.0.0.0
API_PORT=8000
```

**`frontend/.env`**
```env
VITE_API_URL=http://localhost:8000
```

## 🎨 Customization Guide

### 1. Update Business Information

**File**: `Birdieffect Studios.txt`

Replace with your business information:
- Services and pricing
- Company background
- Case studies
- FAQs

**Effect**: Chatbot will use this for RAG responses

---

### 2. Modify Chatbot Personality

**File**: `backend/chatbot_engine.py`

Find the `_create_prompt_template()` method:

```python
template = """You are an AI assistant for Birdieffect Studios...
"""
```

Change to match your brand voice:
- Formal vs casual
- Technical vs simple
- Friendly vs professional

---

### 3. Adjust Response Quality

**File**: `backend/chatbot_engine.py`

In `_initialize_llm()`:

```python
self.llm = Ollama(
    model="llama3.2",
    temperature=0.7,  # Lower = more focused, Higher = more creative
)
```

**Temperature guide**:
- `0.0-0.3`: Factual, consistent
- `0.4-0.7`: Balanced (recommended)
- `0.8-1.0`: Creative, varied

---

### 4. Change Model Size

**For faster responses** (less accurate):
```bash
ollama pull llama3.2:3b
```

**For better quality** (slower):
```bash
ollama pull llama3.2:13b
```

Update in `chatbot_engine.py`:
```python
model="llama3.2:3b"  # or llama3.2:13b
```

---

### 5. Adjust RAG Settings

**File**: `backend/chatbot_engine.py`

**Chunk size** (how documents are split):
```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,    # Smaller = more precise, Larger = more context
    chunk_overlap=200   # Overlap between chunks
)
```

**Retrieval count** (how many chunks to use):
```python
retriever=self.vectorstore.as_retriever(
    search_kwargs={"k": 3}  # Retrieve 3 most relevant chunks
)
```

---

## 🚀 Common Use Cases

### Use Case 1: Lead Qualification

**Scenario**: Capture visitor information and qualify leads

**Customization**:
1. Update prompt to ask qualifying questions
2. Add API endpoint to save lead data
3. Integrate with CRM

**Example prompt addition**:
```python
"After answering questions, politely ask for their:
- Company name
- Industry
- Budget range
- Timeline"
```

---

### Use Case 2: Customer Support

**Scenario**: Answer common questions 24/7

**Customization**:
1. Add FAQ document to knowledge base
2. Create fallback responses for common issues
3. Add escalation to human support

**Implementation**:
```python
# In fallback responses
if "urgent" in message_lower or "emergency" in message_lower:
    return "For urgent matters, please contact support@..."
```

---

### Use Case 3: Product Recommendations

**Scenario**: Recommend services based on needs

**Customization**:
1. Add detailed service information
2. Create decision tree in prompt
3. Add comparison features

**Example**:
```python
"Based on the user's needs, recommend the most suitable service:
- Budget-conscious: Website Audit
- Full transformation: Complete Revamp
- AI-focused: AI Solutions package"
```

---

## 🐛 Troubleshooting

### Issue: Slow Responses

**Symptoms**: Responses take >10 seconds

**Solutions**:
1. Use smaller model: `llama3.2:3b`
2. Enable GPU acceleration
3. Reduce chunk size
4. Lower retrieval count (k=2)

---

### Issue: Inaccurate Responses

**Symptoms**: Chatbot gives wrong information

**Solutions**:
1. Update knowledge base with correct info
2. Lower temperature (0.3-0.5)
3. Increase retrieval count (k=5)
4. Add more specific examples

---

### Issue: Out of Memory

**Symptoms**: Backend crashes, "Out of memory" errors

**Solutions**:
1. Use smaller model: `llama3.2:3b` or `llama3.2:1b`
2. Close other applications
3. Restart Ollama
4. Upgrade RAM

---

### Issue: Connection Errors

**Symptoms**: "Cannot connect to Ollama"

**Solutions**:
1. Start Ollama: `ollama serve`
2. Check port 11434 is available
3. Verify firewall settings
4. Check `OLLAMA_BASE_URL` in .env

---

## 📊 Performance Optimization

### For Speed

1. **Use quantized model**:
   ```bash
   ollama pull llama3.2:7b-q4_0
   ```

2. **Enable GPU**:
   - Ollama automatically uses GPU if available
   - Check with: `nvidia-smi`

3. **Cache responses**:
   ```python
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def get_response(query):
       ...
   ```

### For Quality

1. **Use larger model**:
   ```bash
   ollama pull llama3.2:13b
   ```

2. **Increase context**:
   ```python
   search_kwargs={"k": 5}  # More documents
   ```

3. **Fine-tune prompt**:
   - Add examples
   - Be more specific
   - Include edge cases

### For Scale

1. **Horizontal scaling**:
   - Multiple backend instances
   - Load balancer
   - Shared ChromaDB

2. **Vertical scaling**:
   - More CPU/RAM
   - Add GPU
   - Faster storage (SSD)

---

## 🎓 Learning Resources

### Understanding the Stack

**LLMs & AI**:
- [Ollama Documentation](https://ollama.ai/docs)
- [LangChain Tutorials](https://python.langchain.com/docs/get_started)
- [RAG Explained](https://www.pinecone.io/learn/retrieval-augmented-generation/)

**Backend**:
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)
- [Python Async/Await](https://realpython.com/async-io-python/)

**Frontend**:
- [React Documentation](https://react.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

### Video Tutorials

Search YouTube for:
- "Ollama tutorial"
- "LangChain RAG"
- "FastAPI crash course"
- "React chatbot"

---

## 🤝 Getting Help

### Self-Help

1. **Check documentation** (you're here!)
2. **Review error logs**
3. **Test components individually**
4. **Search for error messages**

### Community Resources

- **Ollama Discord**: https://discord.gg/ollama
- **LangChain Discord**: https://discord.gg/langchain
- **FastAPI Discussions**: https://github.com/tiangolo/fastapi/discussions

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## ✅ Success Checklist

Before going to production:

- [ ] Ollama installed and running
- [ ] Llama 3.2 model downloaded
- [ ] Backend starts without errors
- [ ] Health endpoint returns 200
- [ ] Can send chat messages successfully
- [ ] Responses are accurate and relevant
- [ ] Knowledge base is up to date
- [ ] Environment variables configured
- [ ] SSL/HTTPS enabled (production)
- [ ] Monitoring setup
- [ ] Backups configured
- [ ] Documentation reviewed

---

## 🎉 Next Steps

### Week 1: Testing
- Test with real queries
- Gather feedback
- Refine responses
- Update knowledge base

### Week 2: Optimization
- Monitor performance
- Optimize slow queries
- Add caching
- Tune parameters

### Week 3: Enhancement
- Add analytics
- Implement feedback system
- Create admin dashboard
- Add more features

### Month 2+: Scale
- Deploy to production
- Setup monitoring
- Plan for growth
- Continuous improvement

---

## 💡 Pro Tips

1. **Start simple**: Get basic version working first
2. **Iterate quickly**: Make small changes and test
3. **Monitor everything**: Logs, metrics, user feedback
4. **Document changes**: Keep track of customizations
5. **Backup regularly**: Especially ChromaDB and configs
6. **Test thoroughly**: Before deploying to production
7. **Stay updated**: Keep dependencies current
8. **Engage users**: Collect feedback and improve

---

**You're ready to go! Start with the Quick Test path and explore from there.**

**Questions? Check the documentation or reach out to the community!**

🚀 Happy building!
