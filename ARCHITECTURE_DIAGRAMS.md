# Architecture Diagrams & Technical Specifications

## System Architecture Layers

### 1. Complete System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Browser    │  │  Mobile App  │  │  API Client  │          │
│  │   (React)    │  │   (Future)   │  │   (cURL)     │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼──────────────────┼──────────────────┼─────────────────┘
          │                  │                  │
          └──────────────────┴──────────────────┘
                             │
                    HTTP/REST (JSON)
                             │
┌────────────────────────────▼─────────────────────────────────────┐
│                      APPLICATION LAYER                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              FastAPI Web Server (Port 8000)              │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐         │   │
│  │  │   CORS     │  │ Validation │  │   Routes   │         │   │
│  │  │ Middleware │  │  (Pydantic)│  │  Handler   │         │   │
│  │  └────────────┘  └────────────┘  └────────────┘         │   │
│  └──────────────────────────┬───────────────────────────────┘   │
│                             │                                    │
│  ┌──────────────────────────▼───────────────────────────────┐   │
│  │              Chatbot Engine (LangChain)                  │   │
│  │  ┌─────────────────┐  ┌──────────────────┐              │   │
│  │  │  Conversation   │  │   Prompt         │              │   │
│  │  │  Manager        │  │   Template       │              │   │
│  │  └─────────────────┘  └──────────────────┘              │   │
│  │  ┌─────────────────┐  ┌──────────────────┐              │   │
│  │  │  Memory         │  │   Fallback       │              │   │
│  │  │  Management     │  │   Handler        │              │   │
│  │  └─────────────────┘  └──────────────────┘              │   │
│  └──────────────────────────┬───────────────────────────────┘   │
└─────────────────────────────┼───────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
┌───────────────▼──────────┐  ┌─────────────▼──────────────────┐
│      AI/ML LAYER         │  │      DATA LAYER                │
│  ┌────────────────────┐  │  │  ┌──────────────────────────┐ │
│  │   Ollama Server    │  │  │  │     ChromaDB             │ │
│  │   (Port 11434)     │  │  │  │   Vector Database        │ │
│  │                    │  │  │  │                          │ │
│  │  ┌──────────────┐  │  │  │  │  ┌────────────────────┐ │ │
│  │  │ Llama 3.2    │  │  │  │  │  │  Document Chunks   │ │ │
│  │  │ (7B params)  │  │  │  │  │  │  + Embeddings      │ │ │
│  │  └──────────────┘  │  │  │  │  └────────────────────┘ │ │
│  │                    │  │  │  │  ┌────────────────────┐ │ │
│  │  ┌──────────────┐  │  │  │  │  │  Similarity Index  │ │ │
│  │  │ Model Cache  │  │  │  │  │  │  (HNSW)            │ │ │
│  │  └──────────────┘  │  │  │  │  └────────────────────┘ │ │
│  └────────────────────┘  │  │  └──────────────────────────┘ │
└──────────────────────────┘  └─────────────────────────────────┘
```

## Request Flow Diagram

### Chat Request Processing

```
User Types Message
       │
       ▼
┌──────────────────┐
│  Frontend UI     │
│  - Validate      │
│  - Add to UI     │
└────────┬─────────┘
         │ POST /chat
         │ {message, conversation_id}
         ▼
┌──────────────────┐
│  FastAPI         │
│  - CORS check    │
│  - Validate JSON │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Chatbot Engine  │
│  - Get/Create    │
│    conversation  │
└────────┬─────────┘
         │
         ├─────────────────────┐
         │                     │
         ▼                     ▼
┌─────────────────┐   ┌──────────────────┐
│  ChromaDB       │   │  Conversation    │
│  - Embed query  │   │  Memory          │
│  - Search (k=3) │   │  - Load history  │
│  - Return docs  │   │  - Add context   │
└────────┬────────┘   └────────┬─────────┘
         │                     │
         └──────────┬──────────┘
                    │
                    ▼
         ┌──────────────────┐
         │  Prompt Builder  │
         │  - Template      │
         │  - Context       │
         │  - History       │
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │  Ollama LLM      │
         │  - Generate      │
         │  - Stream tokens │
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │  Response        │
         │  - Format        │
         │  - Add metadata  │
         │  - Save to memory│
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │  FastAPI         │
         │  - JSON response │
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │  Frontend        │
         │  - Display       │
         │  - Update UI     │
         └──────────────────┘
```

## RAG Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    INDEXING PHASE (Startup)                  │
└─────────────────────────────────────────────────────────────┘

Business Document (Birdieffect Studios.txt)
       │
       ▼
┌──────────────────┐
│  Load Document   │
│  - Read file     │
│  - Parse text    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Text Splitter   │
│  - Chunk: 1000   │
│  - Overlap: 200  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Embedding Model │
│  all-MiniLM-L6-v2│
│  - 384 dims      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  ChromaDB        │
│  - Store vectors │
│  - Build index   │
│  - Persist       │
└──────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                   RETRIEVAL PHASE (Per Query)                │
└─────────────────────────────────────────────────────────────┘

User Query
       │
       ▼
┌──────────────────┐
│  Embed Query     │
│  - Same model    │
│  - 384 dims      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Similarity      │
│  Search          │
│  - Cosine sim    │
│  - Top k=3       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Retrieved Docs  │
│  [doc1, doc2,    │
│   doc3]          │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Context Builder │
│  - Combine docs  │
│  - Add to prompt │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  LLM Generation  │
│  - Use context   │
│  - Generate      │
└──────────────────┘
```

## Conversation Memory Architecture

```
┌────────────────────────────────────────────────────┐
│           Conversation Manager                      │
│                                                     │
│  conversations: Dict[str, Chain]                   │
│  memories: Dict[str, Memory]                       │
│                                                     │
│  ┌──────────────────────────────────────────────┐ │
│  │  Conversation ID: "conv_1234567890"          │ │
│  │  ┌────────────────────────────────────────┐  │ │
│  │  │  ConversationBufferMemory              │  │ │
│  │  │  ┌──────────────────────────────────┐  │  │ │
│  │  │  │  Turn 1:                         │  │  │ │
│  │  │  │  Human: "What services?"         │  │  │ │
│  │  │  │  AI: "We offer..."               │  │  │ │
│  │  │  ├──────────────────────────────────┤  │  │ │
│  │  │  │  Turn 2:                         │  │  │ │
│  │  │  │  Human: "Pricing?"               │  │  │ │
│  │  │  │  AI: "Starting at $2,000..."     │  │  │ │
│  │  │  ├──────────────────────────────────┤  │  │ │
│  │  │  │  Turn 3:                         │  │  │ │
│  │  │  │  Human: "AI solutions?"          │  │  │ │
│  │  │  │  AI: "We provide chatbots..."    │  │  │ │
│  │  │  └──────────────────────────────────┘  │  │ │
│  │  └────────────────────────────────────────┘  │ │
│  └──────────────────────────────────────────────┘ │
│                                                     │
│  ┌──────────────────────────────────────────────┐ │
│  │  Conversation ID: "conv_9876543210"          │ │
│  │  (Separate memory)                           │ │
│  └──────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────┘
```

## Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Component Interactions                    │
└─────────────────────────────────────────────────────────────┘

┌──────────┐     1. HTTP Request      ┌──────────┐
│ Frontend │ ───────────────────────▶ │ FastAPI  │
│          │                           │          │
│          │ ◀─────────────────────── │          │
└──────────┘     8. HTTP Response      └────┬─────┘
                                            │
                                            │ 2. Call
                                            ▼
                                       ┌──────────┐
                                       │ Chatbot  │
                                       │ Engine   │
                                       └────┬─────┘
                                            │
                    ┌───────────────────────┼───────────────────────┐
                    │                       │                       │
                    │ 3. Retrieve           │ 4. Load              │ 5. Generate
                    ▼                       ▼                       ▼
              ┌──────────┐            ┌──────────┐           ┌──────────┐
              │ChromaDB  │            │ Memory   │           │ Ollama   │
              │          │            │          │           │   LLM    │
              │          │            │          │           │          │
              └────┬─────┘            └────┬─────┘           └────┬─────┘
                   │                       │                      │
                   │ 6. Context            │ 7. History          │ Response
                   └───────────────────────┴──────────────────────┘
                                           │
                                           ▼
                                    ┌──────────┐
                                    │ Response │
                                    │ Builder  │
                                    └──────────┘
```

## Data Models

### Request/Response Models

```python
# Chat Request
{
    "message": str,              # User's message
    "conversation_id": str?      # Optional conversation ID
}

# Chat Response
{
    "response": str,             # AI's response
    "conversation_id": str,      # Conversation ID
    "timestamp": str,            # ISO 8601 timestamp
    "sources": [str]?            # Optional source documents
}

# Service Info
{
    "services": [
        {
            "name": str,
            "price": str,
            "duration": str,
            "description": str
        }
    ],
    "industries": [str],
    "regions": [str]
}
```

### Internal Data Structures

```python
# Message Object
{
    "id": str,
    "text": str,
    "sender": "user" | "bot",
    "timestamp": datetime
}

# Conversation State
{
    "conversation_id": str,
    "messages": [Message],
    "created_at": datetime,
    "last_active": datetime
}

# Document Chunk
{
    "content": str,
    "metadata": {
        "source": str,
        "chunk_id": int,
        "total_chunks": int
    },
    "embedding": [float]  # 384 dimensions
}
```

## Performance Characteristics

### Latency Breakdown

```
Total Response Time: ~2-5 seconds

┌─────────────────────────────────────────────────┐
│ Component            │ Time      │ Percentage  │
├─────────────────────────────────────────────────┤
│ Network (Client)     │ 50-100ms  │ 2-5%        │
│ FastAPI Processing   │ 10-20ms   │ 0.5-1%      │
│ RAG Retrieval        │ 100-200ms │ 5-10%       │
│ LLM Inference        │ 1.5-4s    │ 75-90%      │
│ Response Formatting  │ 10-20ms   │ 0.5-1%      │
│ Network (Response)   │ 50-100ms  │ 2-5%        │
└─────────────────────────────────────────────────┘

Optimization Targets:
- LLM: Use quantized models, GPU acceleration
- RAG: Cache embeddings, optimize index
- Network: CDN, compression
```

### Resource Usage

```
┌─────────────────────────────────────────────────┐
│ Component      │ CPU    │ RAM     │ Disk       │
├─────────────────────────────────────────────────┤
│ Ollama (7B)    │ 400%   │ 8GB     │ 4GB        │
│ Backend API    │ 50%    │ 500MB   │ 100MB      │
│ ChromaDB       │ 20%    │ 200MB   │ 500MB      │
│ Frontend       │ -      │ -       │ 50MB       │
├─────────────────────────────────────────────────┤
│ Total          │ 470%   │ 8.7GB   │ 4.65GB     │
└─────────────────────────────────────────────────┘

Recommended Hardware:
- CPU: 8+ cores
- RAM: 16GB minimum, 32GB recommended
- Disk: 50GB SSD
- GPU: Optional (NVIDIA with 8GB+ VRAM)
```

## Scalability Patterns

### Horizontal Scaling

```
                    ┌──────────────┐
                    │ Load Balancer│
                    │  (Nginx)     │
                    └──────┬───────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  Backend 1   │   │  Backend 2   │   │  Backend 3   │
│  (FastAPI)   │   │  (FastAPI)   │   │  (FastAPI)   │
└──────┬───────┘   └──────┬───────┘   └──────┬───────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          │
                          ▼
                  ┌──────────────┐
                  │ Shared       │
                  │ ChromaDB     │
                  └──────┬───────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  Ollama 1    │  │  Ollama 2    │  │  Ollama 3    │
└──────────────┘  └──────────────┘  └──────────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────┐
│              Security Layers                     │
└─────────────────────────────────────────────────┘

Internet
    │
    ▼
┌──────────────┐
│   Firewall   │  ← Port filtering (80, 443 only)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  SSL/TLS     │  ← HTTPS encryption
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Rate Limiter │  ← DDoS protection
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ CORS Policy  │  ← Origin validation
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Input Valid. │  ← Pydantic validation
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Application  │  ← Business logic
└──────────────┘
```

## Technology Stack Summary

```
┌─────────────────────────────────────────────────┐
│              Technology Stack                    │
├─────────────────────────────────────────────────┤
│ Layer          │ Technology                     │
├─────────────────────────────────────────────────┤
│ Frontend       │ React 18 + TypeScript          │
│                │ TailwindCSS 3.3                │
│                │ Vite 5                         │
│                │ Lucide Icons                   │
├─────────────────────────────────────────────────┤
│ Backend        │ FastAPI 0.104                  │
│                │ Python 3.10+                   │
│                │ Uvicorn (ASGI server)          │
│                │ Pydantic v2                    │
├─────────────────────────────────────────────────┤
│ AI/ML          │ LangChain                      │
│                │ Ollama                         │
│                │ Llama 3.2 (7B)                 │
│                │ sentence-transformers          │
├─────────────────────────────────────────────────┤
│ Data           │ ChromaDB                       │
│                │ HNSW indexing                  │
│                │ Persistent storage             │
├─────────────────────────────────────────────────┤
│ Infrastructure │ Docker                         │
│                │ Nginx                          │
│                │ Let's Encrypt                  │
└─────────────────────────────────────────────────┘
```

---

**Architecture Version**: 1.0
**Last Updated**: 2025-10-29
**Status**: Production Ready
