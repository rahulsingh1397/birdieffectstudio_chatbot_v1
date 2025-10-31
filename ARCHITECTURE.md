# Architecture Deep Dive

## System Architecture

### 1. **Three-Tier Architecture**

```
┌────────────────────────────────────────────────────────────┐
│                    Presentation Tier                        │
│                  (React Frontend - Port 3000)               │
│  • User Interface                                          │
│  • State Management                                        │
│  • API Communication                                       │
└──────────────────────┬─────────────────────────────────────┘
                       │ REST API (HTTP/JSON)
┌──────────────────────▼─────────────────────────────────────┐
│                    Application Tier                         │
│                 (FastAPI Backend - Port 8000)               │
│  • Business Logic                                          │
│  • Request Routing                                         │
│  • Conversation Management                                 │
│  • LLM Orchestration                                       │
└──────────────────────┬─────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
┌───────▼────────┐          ┌─────────▼──────────┐
│   Data Tier    │          │   AI/ML Tier       │
│  (ChromaDB)    │          │   (Ollama)         │
│  • Embeddings  │          │   • LLM Inference  │
│  • RAG Store   │          │   • Local Runtime  │
└────────────────┘          └────────────────────┘
```

## Core Components

### 1. FastAPI Backend (`main.py`)

**Purpose**: HTTP API server handling client requests

**Key Responsibilities**:
- Expose RESTful endpoints
- Handle CORS for cross-origin requests
- Validate requests with Pydantic models
- Route requests to chatbot engine
- Return structured responses

**Endpoints**:
```python
GET  /              # Root endpoint
GET  /health        # Health check
POST /chat          # Send message
POST /reset         # Reset conversation
GET  /services      # Get services info
```

**Design Patterns**:
- **Dependency Injection**: FastAPI's DI system
- **Singleton**: Single chatbot engine instance
- **Request-Response**: Stateless HTTP communication

### 2. Chatbot Engine (`chatbot_engine.py`)

**Purpose**: Core AI logic and conversation management

**Key Components**:

#### a. LLM Integration
```python
self.llm = Ollama(
    model="llama3.2",
    temperature=0.7,
    base_url="http://localhost:11434"
)
```
- **Model**: Llama 3.2 (7B parameters)
- **Temperature**: Controls randomness (0.7 = balanced)
- **Local**: No external API calls

#### b. Vector Store (RAG)
```python
self.vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=embeddings,
    persist_directory="./chroma_db"
)
```
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2
- **Storage**: Persistent ChromaDB
- **Retrieval**: Top-k semantic search (k=3)

#### c. Conversation Memory
```python
memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True,
    output_key="answer"
)
```
- **Per-conversation**: Unique memory per conversation ID
- **Buffer**: Stores full conversation history
- **Context**: Maintains context across turns

#### d. Retrieval Chain
```python
ConversationalRetrievalChain.from_llm(
    llm=self.llm,
    retriever=self.vectorstore.as_retriever(),
    memory=memory,
    return_source_documents=True
)
```
- **Combines**: LLM + Retriever + Memory
- **Flow**: Query → Retrieve → Generate → Return
- **Sources**: Returns source documents for transparency

**Design Patterns**:
- **Factory**: Creates chains per conversation
- **Strategy**: Fallback strategy when LLM unavailable
- **Template Method**: Prompt template customization

### 3. Frontend Architecture

#### Component Hierarchy
```
App
├── Hero
│   └── onOpenChat callback
├── Services
│   └── Service cards
└── ChatWidget
    ├── Message list
    ├── Input field
    └── API integration
```

#### State Management
- **Local State**: `useState` for UI state
- **Conversation ID**: Persistent across messages
- **Message History**: Array of message objects

#### API Client (`services/api.ts`)
```typescript
// Centralized API communication
sendMessage(message, conversationId)
resetConversation(conversationId)
getServices()
healthCheck()
```

## Data Flow

### Chat Message Flow

```
1. User Input
   ↓
2. Frontend: ChatWidget captures input
   ↓
3. Frontend: sendMessage() API call
   ↓
4. Backend: /chat endpoint receives request
   ↓
5. Backend: chatbot_engine.get_response()
   ↓
6. RAG: Retrieve relevant documents from ChromaDB
   ↓
7. LLM: Generate response with context
   ↓
8. Backend: Return ChatResponse
   ↓
9. Frontend: Display bot message
   ↓
10. Frontend: Update conversation history
```

### RAG Pipeline

```
1. Document Loading
   • Read Birdieffect Studios.txt
   • Parse and clean text
   ↓
2. Text Splitting
   • Chunk size: 1000 characters
   • Overlap: 200 characters
   • Preserve context at boundaries
   ↓
3. Embedding Generation
   • Model: all-MiniLM-L6-v2
   • Dimension: 384
   • Normalize vectors
   ↓
4. Vector Storage
   • Store in ChromaDB
   • Index for fast retrieval
   • Persist to disk
   ↓
5. Query Processing
   • User query → embedding
   • Semantic search (cosine similarity)
   • Retrieve top-3 chunks
   ↓
6. Context Assembly
   • Combine retrieved chunks
   • Add to prompt template
   • Include conversation history
   ↓
7. LLM Generation
   • Generate response
   • Return with sources
```

## Scalability Considerations

### Horizontal Scaling

**Backend**:
- Stateless API design allows multiple instances
- Load balancer distributes requests
- Shared ChromaDB or replicated stores

**LLM**:
- Multiple Ollama instances
- GPU-based load distribution
- Model serving with vLLM or TGI

### Vertical Scaling

**Memory**:
- Llama 3.2 7B: ~8GB RAM minimum
- ChromaDB: Scales with document size
- Conversation buffers: ~1MB per active conversation

**CPU/GPU**:
- CPU inference: 4+ cores recommended
- GPU inference: NVIDIA GPU with 8GB+ VRAM
- Quantization reduces requirements

### Performance Optimization

1. **Response Caching**
   ```python
   # Cache common queries
   cache = {}
   if query in cache:
       return cache[query]
   ```

2. **Batch Processing**
   ```python
   # Process multiple embeddings at once
   embeddings = model.encode(texts, batch_size=32)
   ```

3. **Async Operations**
   ```python
   # Non-blocking I/O
   async def get_response(...):
       result = await chain.arun(...)
   ```

4. **Model Quantization**
   ```bash
   # Use 4-bit quantized model
   ollama pull llama3.2:7b-q4_0
   ```

## Security Architecture

### 1. Input Validation
```python
class ChatMessage(BaseModel):
    message: str  # Pydantic validates type
    conversation_id: Optional[str] = None
```

### 2. CORS Configuration
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Whitelist
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. Rate Limiting (Recommended)
```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.post("/chat")
@limiter.limit("10/minute")
async def chat(...):
    ...
```

### 4. Data Privacy
- **Local LLM**: No data sent to external APIs
- **Conversation Isolation**: Separate memory per conversation
- **No Logging**: Sensitive data not logged by default

## Monitoring & Observability

### Key Metrics

1. **Latency**
   - P50, P95, P99 response times
   - LLM inference time
   - RAG retrieval time

2. **Throughput**
   - Requests per second
   - Concurrent conversations
   - Messages per conversation

3. **Resource Usage**
   - CPU/GPU utilization
   - Memory consumption
   - Disk I/O for ChromaDB

4. **Error Rates**
   - Failed requests
   - LLM timeouts
   - Vector store errors

### Logging Strategy

```python
import logging

logger = logging.getLogger(__name__)

# Request logging
logger.info(f"Chat request: {message.message[:50]}...")

# Error logging
logger.error(f"LLM error: {str(e)}", exc_info=True)

# Performance logging
logger.debug(f"Response time: {elapsed_time:.2f}s")
```

## Deployment Architecture

### Development
```
localhost:3000 (Frontend)
    ↓
localhost:8000 (Backend API)
    ↓
localhost:11434 (Ollama)
```

### Production

```
CDN (Frontend)
    ↓
Load Balancer
    ↓
Backend Servers (N instances)
    ↓
Ollama Cluster
    ↓
Shared ChromaDB / Replicated
```

### Docker Compose Example

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
    depends_on:
      - ollama
  
  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://backend:8000

volumes:
  ollama_data:
```

## Technology Choices Rationale

### Why FastAPI?
- **Performance**: Async support, fast JSON serialization
- **Developer Experience**: Auto-generated docs, type hints
- **Modern**: Built on Starlette and Pydantic

### Why Ollama?
- **Local**: No API costs, data privacy
- **Easy**: Simple installation and model management
- **Compatible**: Works with LangChain seamlessly

### Why LangChain?
- **Abstraction**: High-level LLM operations
- **RAG**: Built-in retrieval chains
- **Memory**: Conversation management out-of-the-box

### Why ChromaDB?
- **Lightweight**: Easy to set up and use
- **Persistent**: Data survives restarts
- **Fast**: Optimized for similarity search

### Why React + TypeScript?
- **Type Safety**: Catch errors at compile time
- **Ecosystem**: Rich component libraries
- **Performance**: Virtual DOM, code splitting

## Future Enhancements

### 1. Advanced RAG
- **Hybrid Search**: Combine semantic + keyword search
- **Re-ranking**: Improve retrieval quality
- **Multi-query**: Generate multiple queries for better coverage

### 2. Fine-tuning
- **Custom Model**: Fine-tune Llama on business data
- **LoRA**: Efficient fine-tuning with adapters
- **Evaluation**: Measure performance improvements

### 3. Multi-modal
- **Image Support**: Handle product images
- **Document Upload**: Process PDFs, DOCX
- **Voice**: Speech-to-text integration

### 4. Analytics
- **Dashboard**: Conversation analytics
- **A/B Testing**: Test different prompts
- **User Feedback**: Collect ratings

### 5. Advanced Features
- **Multi-language**: Support multiple languages
- **Personalization**: User-specific responses
- **Integrations**: CRM, email, calendar
- **Streaming**: Real-time response streaming

## Conclusion

This architecture provides:
- ✅ **Scalability**: Horizontal and vertical scaling options
- ✅ **Performance**: Optimized for low latency
- ✅ **Privacy**: Local LLM, no external API calls
- ✅ **Maintainability**: Clean separation of concerns
- ✅ **Extensibility**: Easy to add new features
- ✅ **Cost-effective**: Open-source stack, no API costs
