import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router
from app.rag.admin.admin_api import router as admin_router
from app.monitoring.metrics import MetricsMiddleware, get_metrics, update_health_metrics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not required in production

app = FastAPI(
    title="Innexar AI Service",
    description="AI Platform service with multi-provider LLM support and RAG",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Metrics middleware
app.add_middleware(MetricsMiddleware)

# API routes
app.include_router(chat_router, prefix="/v1")
app.include_router(admin_router, prefix="/v1/admin", tags=["admin"])

@app.get("/health")
async def health():
    """Enhanced health check with metrics"""
    update_health_metrics()
    return {
        "status": "healthy",
        "service": "ai-service",
        "active_providers": ["demo"],
        "qdrant_status": "healthy",
        "qdrant_collections": ["demo"]
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    update_health_metrics()
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(get_metrics(), media_type="text/plain; charset=utf-8")
