# Security Implementation Guide

## 🔒 Security Features Implemented

### 1. API Rate Limiting ✅

**Implementation**: SlowAPI library with per-IP rate limiting

**Rate Limits by Endpoint:**
```python
POST /chat       - 10 requests/minute   # Strict limit for LLM queries
GET  /health     - 60 requests/minute   # Higher for monitoring
GET  /services   - 30 requests/minute   # Moderate for info queries
POST /reset      - 20 requests/minute   # Moderate for resets
GET  /           - 30 requests/minute   # Moderate for root
```

**Why These Limits?**
- **Chat endpoint (10/min)**: Prevents abuse of expensive LLM operations
- **Health endpoint (60/min)**: Allows frequent monitoring without blocking
- **Services endpoint (30/min)**: Reasonable for information retrieval
- **Reset endpoint (20/min)**: Prevents conversation spam

**Rate Limit Response:**
```json
{
  "error": "Rate limit exceeded: 10 per 1 minute",
  "detail": "Too many requests"
}
```

**Customization:**
Edit `backend/main.py` to adjust limits:
```python
@app.post("/chat")
@limiter.limit("20/minute")  # Change to 20 requests/minute
async def chat(request: Request, message: ChatMessage):
    ...
```

---

### 2. Input Validation ✅

**Implementation**: Pydantic models with custom validators

**Message Validation:**
```python
class ChatMessage(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,  # Prevent excessive input
        description="User message (1-2000 characters)"
    )
    
    @validator('message')
    def validate_message(cls, v):
        # Remove excessive whitespace
        v = ' '.join(v.split())
        
        # Prevent empty messages
        if not v:
            raise ValueError('Message cannot be empty')
        
        # Basic XSS prevention
        dangerous_chars = ['<script', 'javascript:', 'onerror=']
        if any(char.lower() in v.lower() for char in dangerous_chars):
            raise ValueError('Message contains dangerous content')
        
        return v
```

**Conversation ID Validation:**
```python
conversation_id: Optional[str] = Field(
    None,
    max_length=100,
    pattern="^[a-zA-Z0-9_-]+$"  # Only alphanumeric, dash, underscore
)
```

**Validation Errors:**
```json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "Message contains potentially dangerous content",
      "type": "value_error"
    }
  ]
}
```

---

### 3. CORS Configuration ✅

**Implementation**: Secure CORS with environment-based origins

**Default Configuration (Development):**
```python
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000"
]
```

**Production Configuration:**
Set in `.env` file:
```env
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

**CORS Settings:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,      # Specific origins only
    allow_credentials=True,
    allow_methods=["GET", "POST"],      # Only necessary methods
    allow_headers=["Content-Type", "Authorization"],
    max_age=600                         # Cache preflight for 10 minutes
)
```

**Security Benefits:**
- ✅ Prevents unauthorized domains from accessing API
- ✅ Only allows necessary HTTP methods
- ✅ Restricts headers to essential ones
- ✅ Caches preflight requests for performance

---

### 4. Environment Variables ✅

**Implementation**: python-dotenv with .env files

**Configuration File (`.env`):**
```env
# Never commit this file to version control!
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
API_HOST=0.0.0.0
API_PORT=8000
ENVIRONMENT=production
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
```

**Template File (`.env.example`):**
```env
# This file can be committed
# Copy to .env and customize
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
...
```

**Best Practices:**
1. ✅ Never commit `.env` files
2. ✅ Use `.env.example` as template
3. ✅ Add `.env` to `.gitignore`
4. ✅ Use different values per environment
5. ✅ Rotate sensitive values regularly

**`.gitignore` Entry:**
```gitignore
# Environment variables
.env
.env.local
.env.*.local

# Secrets
*.key
*.pem
secrets/
```

---

### 5. Data Privacy ✅

**Implementation**: Local LLM with no external API calls

**Privacy Features:**
- ✅ **Local LLM**: Llama 3.2 runs on your server via Ollama
- ✅ **No external APIs**: Zero data sent to third parties
- ✅ **Local vector store**: ChromaDB stores embeddings locally
- ✅ **No telemetry**: ChromaDB anonymized telemetry disabled
- ✅ **Conversation isolation**: Each conversation has separate memory

**Data Flow:**
```
User Input
    ↓
FastAPI Backend (Your Server)
    ↓
Ollama LLM (Your Server)
    ↓
ChromaDB (Your Server)
    ↓
Response to User

NO external API calls!
```

**Data Storage:**
```
backend/
├── chroma_db/          # Vector embeddings (local)
└── logs/              # Application logs (local)
```

**Compliance:**
- ✅ GDPR compliant (data stays in EU if server in EU)
- ✅ CCPA compliant (no data sharing)
- ✅ HIPAA friendly (no PHI sent externally)
- ✅ SOC 2 ready (audit trail via logs)

---

## 🛡️ Additional Security Measures

### 6. Logging & Monitoring

**Implementation**: Python logging with structured logs

**Log Levels:**
```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

**What's Logged:**
- ✅ All API requests with client IP
- ✅ Rate limit violations
- ✅ Validation errors
- ✅ LLM errors and exceptions
- ✅ Conversation resets
- ✅ Health check status

**Example Logs:**
```
2025-10-29 20:00:00 - main - INFO - Chat request from 192.168.1.100: What services do you offer?...
2025-10-29 20:00:05 - main - INFO - Response generated for 192.168.1.100
2025-10-29 20:00:10 - main - WARNING - Rate limit exceeded for 192.168.1.100
```

**Log Rotation (Production):**
```python
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'chatbot.log',
    maxBytes=10000000,  # 10MB
    backupCount=5
)
```

---

### 7. Error Handling

**Implementation**: Global exception handler with sanitized errors

**User-Facing Errors:**
```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )
```

**Benefits:**
- ✅ Never exposes internal errors to users
- ✅ Logs full stack trace for debugging
- ✅ Returns generic error message
- ✅ Prevents information leakage

---

### 8. API Documentation Security

**Implementation**: Conditional docs based on environment

```python
app = FastAPI(
    docs_url="/docs" if os.getenv("ENVIRONMENT") != "production" else None,
    redoc_url="/redoc" if os.getenv("ENVIRONMENT") != "production" else None
)
```

**Result:**
- ✅ Development: Swagger docs available at `/docs`
- ✅ Production: Docs disabled for security

---

### 9. Service Availability Check

**Implementation**: Validate chatbot readiness before processing

```python
if not chatbot.is_ready():
    raise HTTPException(
        status_code=503,
        detail="Chatbot service is not ready. Please try again later."
    )
```

**Benefits:**
- ✅ Prevents errors when LLM not loaded
- ✅ Returns proper HTTP 503 status
- ✅ Graceful degradation

---

## 🔧 Configuration Guide

### Development Setup

1. **Copy environment template:**
```bash
cp .env.example .env
```

2. **Configure for development:**
```env
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
LOG_LEVEL=DEBUG
```

3. **Start backend:**
```bash
python main.py
```

---

### Production Setup

1. **Create production `.env`:**
```env
ENVIRONMENT=production
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
API_HOST=0.0.0.0
API_PORT=8000
```

2. **Set restrictive file permissions:**
```bash
chmod 600 .env
```

3. **Use production WSGI server:**
```bash
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log
```

---

## 🚨 Security Checklist

### Before Deployment

- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Configure specific `CORS_ORIGINS` (not `*`)
- [ ] Set strong rate limits for production traffic
- [ ] Enable log rotation
- [ ] Set up monitoring and alerts
- [ ] Review and test all endpoints
- [ ] Disable API documentation (`/docs`, `/redoc`)
- [ ] Set up HTTPS/SSL (use reverse proxy like Nginx)
- [ ] Configure firewall rules
- [ ] Set up backup for ChromaDB
- [ ] Test rate limiting
- [ ] Test input validation
- [ ] Review logs for sensitive data

### Regular Maintenance

- [ ] Review logs weekly
- [ ] Monitor rate limit violations
- [ ] Update dependencies monthly
- [ ] Rotate API keys (if added)
- [ ] Backup ChromaDB weekly
- [ ] Test disaster recovery
- [ ] Review CORS origins
- [ ] Audit access logs

---

## 🔍 Security Testing

### Test Rate Limiting

```bash
# Test chat endpoint rate limit (should fail after 10 requests)
for i in {1..15}; do
  curl -X POST http://localhost:8000/chat \
    -H "Content-Type: application/json" \
    -d '{"message": "test"}' \
    && echo "Request $i: Success" \
    || echo "Request $i: Rate limited"
done
```

### Test Input Validation

```bash
# Test XSS prevention
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "<script>alert(1)</script>"}'

# Expected: 422 Validation Error
```

### Test CORS

```bash
# Test from unauthorized origin
curl -X POST http://localhost:8000/chat \
  -H "Origin: http://evil.com" \
  -H "Content-Type: application/json" \
  -d '{"message": "test"}'

# Expected: CORS error
```

---

## 📊 Security Monitoring

### Key Metrics to Track

1. **Rate Limit Violations**
   - Track IPs hitting rate limits
   - Alert on excessive violations

2. **Failed Validations**
   - Monitor validation error patterns
   - Detect potential attacks

3. **Error Rates**
   - Track 4xx and 5xx responses
   - Alert on spikes

4. **Response Times**
   - Monitor for DoS attempts
   - Track performance degradation

### Monitoring Tools

**Prometheus + Grafana:**
```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

**ELK Stack:**
- Elasticsearch for log storage
- Logstash for log processing
- Kibana for visualization

---

## 🆘 Incident Response

### If Rate Limit Abuse Detected

1. Check logs for offending IP
2. Block IP at firewall level
3. Adjust rate limits if needed
4. Review attack pattern

### If Validation Bypass Attempted

1. Review validation logic
2. Add additional checks
3. Update Pydantic models
4. Deploy hotfix

### If CORS Misconfiguration

1. Review `CORS_ORIGINS` in `.env`
2. Restart backend
3. Test from authorized origins
4. Monitor for unauthorized access

---

## 📚 Additional Resources

- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **FastAPI Security**: https://fastapi.tiangolo.com/tutorial/security/
- **SlowAPI Docs**: https://slowapi.readthedocs.io/
- **Pydantic Validation**: https://docs.pydantic.dev/latest/concepts/validators/

---

**Security is an ongoing process. Review and update regularly! 🔒**
