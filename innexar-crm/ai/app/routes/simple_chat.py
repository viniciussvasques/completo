"""
Simple chat routes - minimal version
"""

from fastapi import APIRouter
from pydantic import BaseModel
import time

router = APIRouter()

class SimpleChatRequest(BaseModel):
    message: str
    language: str = "pt"

class SimpleChatResponse(BaseModel):
    response: str
    session_id: str = "simple-session"
    language: str = "pt"
    timestamp: str

@router.post("/message", response_model=SimpleChatResponse)
async def simple_chat(request: SimpleChatRequest):
    """Simple chat endpoint"""
    start_time = time.time()

    # Simple response logic
    message_lower = request.message.lower()

    if "olá" in message_lower or "oi" in message_lower:
        response = "Olá! Sou Helena, assistente virtual da Innexar. Como posso ajudar você hoje?"
    elif "orcamento" in message_lower or "preço" in message_lower:
        response = "Para preparar um orçamento personalizado, preciso de algumas informações: seu nome, email, telefone e uma descrição do projeto. Podemos agendar uma reunião?"
    elif "contato" in message_lower:
        response = "Você pode nos contatar pelo email: contato@innexar.app ou WhatsApp: +55 11 99999-9999. Também estamos disponíveis para reunião online."
    else:
        response = f"Entendi sua mensagem: '{request.message}'. Sou uma assistente em desenvolvimento. Para mais informações sobre desenvolvimento de software, visite innexar.app"

    return SimpleChatResponse(
        response=response,
        session_id="simple-session",
        language=request.language,
        timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    )

@router.get("/health")
async def health():
    """Simple health check"""
    return {
        "status": "healthy",
        "service": "ai-simple",
        "timestamp": time.time()
    }
