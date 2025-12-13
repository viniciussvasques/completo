from fastapi import APIRouter, HTTPException
from typing import Optional
from app.schemas.chat import (
    ChatRequest, ChatResponse, ParseActionsRequest,
    ParseActionsResponse, HealthResponse
)
from app.core.actions import extract_actions_from_text
from app.core.providers.provider_manager import provider_manager
from app.core.rag.rag_service import rag_service
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Main chat endpoint with LLM providers and RAG support"""
    try:
        # Build enhanced prompt with context
        prompt = req.message

        # Add RAG context if available and enabled
        rag_context = None
        if settings.enable_rag and rag_service.is_available():
            rag_result = await rag_service.search(req.message, limit=3)
            if rag_result["documents"]:
                context_text = rag_result["context"]
                prompt = f"Context from knowledge base:\n{context_text}\n\nUser question: {req.message}"
                rag_context = rag_result

        # Determine temperature (deterministic for actions)
        temperature = settings.deterministic_temperature if req.force_low_temp else settings.default_temperature

        # Generate response using provider manager
        provider_response = await provider_manager.generate(
            prompt=prompt,
            provider=req.provider,
            max_tokens=req.max_tokens,
            temperature=temperature
        )

        if provider_response.error:
            raise HTTPException(status_code=500, detail=f"LLM generation failed: {provider_response.error}")

        # Extract actions from response
        actions = extract_actions_from_text(provider_response.text)

        # Build diagnostics
        diagnostics = {
            "service": "ai-service-v1",
            "temperature_used": temperature,
            "max_tokens": req.max_tokens,
            "rag_available": rag_service.is_available(),
            "providers_available": provider_manager.get_available_providers()
        }

        if provider_response.latency:
            diagnostics["latency_ms"] = round(provider_response.latency * 1000, 2)

        if provider_response.usage:
            diagnostics["usage"] = provider_response.usage

        return ChatResponse(
            response=provider_response.text,
            actions=actions,
            session_id=req.session_id,
            diagnostics=diagnostics,
            model_used=provider_response.model_used,
            rag_context=rag_context
        )

    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/parse-actions", response_model=ParseActionsResponse)
async def parse_actions(req: ParseActionsRequest):
    """Endpoint to parse actions from text without LLM generation"""
    actions = extract_actions_from_text(req.text)
    return ParseActionsResponse(actions=actions)


@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        providers_available=provider_manager.get_available_providers()
    )
