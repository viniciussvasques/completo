"""
Sistema de IA Avançado - Innexar CRM
FastAPI Application com RAG, LLM Multi-Provider e Actions Automáticas
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog
import time
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import init_database, get_db
from app.core.models import init_models
from app.routes.chat import router as chat_router
from app.api.ai_public import router as ai_public_router
# No complex imports needed

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("🚀 Starting Innexar AI System")

    try:
        # Simple initialization
        await init_database()
        logger.info("📊 Database initialized")

        await init_models()
        logger.info("🗄️ Models initialized")

        logger.info("🎯 Innexar AI System fully operational!")

    except Exception as e:
        logger.error("❌ Failed to initialize AI System", error=str(e))
        raise

    yield

    # Cleanup
    logger.info("🛑 Shutting down Innexar AI System")

# Create FastAPI app
app = FastAPI(
    title="Innexar AI System",
    description="Sistema de IA Avançado com RAG para CRM Innexar",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    # Log request
    logger.info(
        "📨 Incoming request",
        method=request.method,
        url=str(request.url),
        client=request.client.host if request.client else None
    )

    try:
        response = await call_next(request)

        # Log response
        process_time = time.time() - start_time
        logger.info(
            "📤 Request completed",
            status_code=response.status_code,
            process_time=f"{process_time:.3f}s"
        )

        return response

    except Exception as e:
        # Log error
        process_time = time.time() - start_time
        logger.error(
            "💥 Request failed",
            error=str(e),
            process_time=f"{process_time:.3f}s"
        )
        raise

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "💥 Unhandled exception",
        error=str(exc),
        url=str(request.url),
        method=request.method
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Erro interno do servidor",
                "details": str(exc) if settings.debug else None
            }
        }
    )

# Include routers
app.include_router(chat_router, tags=["chat"])
app.include_router(ai_public_router, prefix="/api", tags=["ai-public"])
# app.include_router(simple_chat_router, prefix="/api", tags=["simple_chat"])

# Root endpoint
@app.get("/")
async def root():
    return {
        "service": "Innexar AI System",
        "version": "1.0.0",
        "status": "operational",
        "features": [
            "RAG (Retrieval-Augmented Generation)",
            "Multi-LLM Support (OpenAI, Gemini, Claude)",
            "Automated Actions",
            "CRM Integration",
            "Vector Search"
        ]
    }

# Test endpoint
@app.post("/test-message")
async def test_message(request: dict):
    """Test message endpoint"""
    message = request.get("message", "")
    return {
        "success": True,
        "response": f"Olá! Você disse: {message}. Esta é uma resposta de teste do assistente Helena.",
        "session_id": request.get("session_id", "test"),
        "timestamp": "2025-01-01T00:00:00Z",
        "error": False
    }

# Health endpoint
@app.get("/health")
async def health():
    """Basic health check"""
    return {"status": "healthy", "timestamp": time.time()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )

