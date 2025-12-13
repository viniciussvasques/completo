import logging
from fastapi import FastAPI
from app.api.chat import router as chat_router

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

app.include_router(chat_router, prefix="/v1")

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "ai-service"}
