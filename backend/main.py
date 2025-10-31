from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import os
import logging
from datetime import datetime
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from dotenv import load_dotenv

from chatbot_engine import ChatbotEngine

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Birdieffect Studios Chatbot API",
    description="FAQ-focused AI chatbot backend with RAG",
    version="1.0.0",
    docs_url="/docs" if os.getenv("ENVIRONMENT") != "production" else None,
    redoc_url="/redoc" if os.getenv("ENVIRONMENT") != "production" else None
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Get allowed origins from environment or use defaults
ALLOWED_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000"
).split(",")

# CORS middleware with secure configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Only allow necessary methods
    allow_headers=["Content-Type", "Authorization"],
    max_age=600  # Cache preflight requests for 10 minutes
)

logger.info(f"CORS enabled for origins: {ALLOWED_ORIGINS}")

# Initialize chatbot engine
chatbot = ChatbotEngine()

class ChatMessage(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User message (1-2000 characters)"
    )
    conversation_id: Optional[str] = Field(
        None,
        max_length=100,
        pattern="^[a-zA-Z0-9_-]+$",
        description="Optional conversation ID (alphanumeric, dash, underscore)"
    )
    
    @validator('message')
    def validate_message(cls, v):
        # Remove excessive whitespace
        v = ' '.join(v.split())
        if not v:
            raise ValueError('Message cannot be empty or only whitespace')
        # Basic XSS prevention
        dangerous_chars = ['<script', 'javascript:', 'onerror=']
        if any(char.lower() in v.lower() for char in dangerous_chars):
            raise ValueError('Message contains potentially dangerous content')
        return v
    
    @validator('conversation_id')
    def validate_conversation_id(cls, v):
        if v and len(v) > 100:
            raise ValueError('Conversation ID too long')
        return v

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    timestamp: str
    sources: Optional[List[str]] = None

@app.get("/")
@limiter.limit("30/minute")
async def root(request: Request):
    """Root endpoint with API information"""
    return {
        "message": "Birdieffect Studios Chatbot API",
        "status": "active",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "chat": "/chat",
            "services": "/services",
            "reset": "/reset"
        }
    }

@app.get("/health")
@limiter.limit("60/minute")
async def health_check(request: Request):
    """Health check endpoint - higher rate limit for monitoring"""
    is_ready = chatbot.is_ready()
    logger.debug(f"Health check: LLM ready={is_ready}")
    return {
        "status": "healthy" if is_ready else "degraded",
        "llm_loaded": is_ready,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/chat", response_model=ChatResponse)
@limiter.limit("10/minute")  # Strict rate limit for chat endpoint
async def chat(request: Request, message: ChatMessage):
    """
    Process a chat message and return AI response
    
    Rate limit: 10 requests per minute per IP
    """
    client_ip = get_remote_address(request)
    logger.info(f"Chat request from {client_ip}: {message.message[:50]}...")
    
    try:
        # Validate chatbot is ready
        if not chatbot.is_ready():
            logger.error("Chatbot not ready")
            raise HTTPException(
                status_code=503,
                detail="Chatbot service is not ready. Please try again later."
            )
        
        # Get response from chatbot
        response, sources = await chatbot.get_response(
            message.message,
            message.conversation_id
        )
        
        logger.info(f"Response generated for {client_ip}")
        
        return ChatResponse(
            response=response,
            conversation_id=message.conversation_id or "new",
            timestamp=datetime.now().isoformat(),
            sources=sources[:3] if sources else None  # Limit sources to 3
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred processing your request. Please try again."
        )

@app.post("/reset")
@limiter.limit("20/minute")
async def reset_conversation(request: Request, conversation_id: str = Field(..., max_length=100)):
    """
    Reset a conversation history
    
    Rate limit: 20 requests per minute per IP
    """
    client_ip = get_remote_address(request)
    logger.info(f"Reset request from {client_ip} for conversation: {conversation_id}")
    
    try:
        # Validate conversation_id format
        if not conversation_id or len(conversation_id) > 100:
            raise HTTPException(
                status_code=400,
                detail="Invalid conversation ID"
            )
        
        chatbot.reset_conversation(conversation_id)
        logger.info(f"Conversation {conversation_id} reset successfully")
        
        return {
            "message": "Conversation reset successfully",
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resetting conversation: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to reset conversation")

@app.get("/services")
@limiter.limit("30/minute")
async def get_services(request: Request):
    """
    Get available services information
    
    Rate limit: 30 requests per minute per IP
    """
    logger.debug(f"Services request from {get_remote_address(request)}")
    
    try:
        services_info = chatbot.get_services_info()
        return services_info
    except Exception as e:
        logger.error(f"Error getting services: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve services information")

# Global exception handler for unhandled errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )

if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    logger.info(f"Starting Birdieffect Studios Chatbot API on {host}:{port}")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
        access_log=True
    )
