"""
Chat API Routes
Main endpoint for AI-powered conversations with RAG and actions
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
import time

from app.core.config import settings

router = APIRouter()

# Dependency injection
# No complex dependencies needed

# Pydantic models
class ChatRequest(BaseModel):
    """Chat request model"""
    message: str = Field(..., min_length=1, max_length=2000, description="User message")
    session_id: Optional[str] = Field(None, description="Conversation session ID")
    language: str = Field("pt", description="Response language")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

    class Config:
        schema_extra = {
            "example": {
                "message": "Olá, quero saber sobre desenvolvimento web",
                "session_id": "sess_123456",
                "language": "pt",
                "context": {
                    "user_info": {"name": "João Silva"},
                    "source": "website"
                }
            }
        }

class ChatResponse(BaseModel):
    """Chat response model"""
    response: str = Field(..., description="AI response text")
    session_id: str = Field(..., description="Conversation session ID")
    language: str = Field(..., description="Response language")
    actions_executed: List[Dict[str, Any]] = Field(default_factory=list, description="Executed actions")
    rag_context_used: bool = Field(False, description="Whether RAG context was used")
    model_used: Optional[str] = Field(None, description="LLM model used")
    tokens_used: Optional[int] = Field(None, description="Tokens consumed")
    processing_time: float = Field(..., description="Processing time in seconds")
    timestamp: str = Field(..., description="Response timestamp")

class ActionPreviewRequest(BaseModel):
    """Request to preview actions from a message"""
    message: str = Field(..., min_length=1, max_length=2000, description="Message to analyze")
    context: Optional[Dict[str, Any]] = Field(None, description="Context for analysis")

class ActionPreviewResponse(BaseModel):
    """Response with action preview"""
    actions: List[Dict[str, Any]] = Field(..., description="Detected actions")
    confidence: float = Field(..., description="Detection confidence")

@router.post("/message", response_model=ChatResponse)
async def chat_with_ai(
    request: ChatRequest
):
    """
    Simplified chat endpoint - returns basic responses
    """
    start_time = time.time()

    try:
        # Simple response logic
        session_id = request.session_id or f"session_{int(start_time)}"

        # Basic responses based on message content
        message_lower = request.message.lower()

        if "olá" in message_lower or "oi" in message_lower:
            response = "Olá! Sou Helena, assistente virtual da Innexar. Como posso ajudar você hoje?"
        elif "orcamento" in message_lower or "preço" in message_lower:
            response = "Para preparar um orçamento personalizado, preciso de algumas informações: seu nome, email, telefone e uma descrição do projeto. Podemos agendar uma reunião?"
        elif "contato" in message_lower:
            response = "Você pode nos contatar pelo email: contato@innexar.app ou WhatsApp: +55 11 99999-9999. Também estamos disponíveis para reunião online."
        else:
            response = f"Entendi sua mensagem: '{request.message}'. Sou uma assistente em desenvolvimento. Para mais informações sobre desenvolvimento de software, visite innexar.app"

        # Return simplified response
        processing_time = time.time() - start_time
        return ChatResponse(
            response=response,
            session_id=session_id,
            language=request.language or "pt",
            actions_executed=[],
            rag_context_used=False,
            model_used="simple-responses",
            tokens_used=0,
            processing_time=round(processing_time, 3),
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        )

    except Exception as e:
        processing_time = time.time() - start_time
        print(f"Chat error: {e}")

        return ChatResponse(
            response="Desculpe, ocorreu um erro técnico. Nossa equipe foi notificada e entrará em contato em breve.",
            session_id=request.session_id or "error",
            language=request.language or "pt",
            actions_executed=[],
            rag_context_used=False,
            processing_time=round(processing_time, 3),
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        )

        # Extract and execute actions
        actions = action_system.extract_actions_from_response(rag_response["response"])
        action_results = []

        if actions:
            action_results = await action_system.execute_actions(actions, session_id)

            # Log actions in background
            background_tasks.add_task(
                _log_actions_background,
                actions,
                action_results,
                session_id
            )

        # Save messages to conversation
        await conversation_manager.save_message(session_id, "user", request.message)
        await conversation_manager.save_message(session_id, "assistant", rag_response["response"])

        # Update conversation metadata
        await conversation_manager.update_conversation_metadata(
            session_id,
            {
                "last_interaction": time.time(),
                "total_messages": conv_context.get("total_messages", 0) + 2,
                "actions_executed": len(action_results),
                "rag_used": rag_response["rag_context_used"]
            }
        )

        processing_time = time.time() - start_time

        return ChatResponse(
            response=rag_response["response"],
            session_id=session_id,
            language=request.language,
            actions_executed=action_results,
            rag_context_used=rag_response["rag_context_used"],
            model_used=rag_response.get("model_used"),
            tokens_used=rag_response.get("tokens_used"),
            processing_time=round(processing_time, 3),
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        )

    except Exception as e:
        processing_time = time.time() - start_time

        # Log error
        print(f"Chat error: {e}")

        # Return safe fallback response
        return ChatResponse(
            response="Desculpe, ocorreu um erro técnico. Nossa equipe foi notificada e entrará em contato em breve.",
            session_id=request.session_id or "error",
            language=request.language,
            actions_executed=[],
            rag_context_used=False,
            processing_time=round(processing_time, 3),
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        )

@router.post("/preview-actions", response_model=ActionPreviewResponse)
async def preview_actions(
    request: ActionPreviewRequest
):
    """
    Preview what actions would be executed from a message
    Useful for testing and validation
    """
    try:
        # Simple action detection for now
        actions = []
        message_lower = request.message.lower()

        if "orcamento" in message_lower or "preço" in message_lower:
            actions.append({"type": "quote_request", "description": "Solicitar orçamento"})
        elif "contato" in message_lower:
            actions.append({"type": "contact_request", "description": "Solicitar contato"})
        elif "email" in message_lower or "newsletter" in message_lower:
            actions.append({"type": "email_subscription", "description": "Inscrever no email"})

        simulated_response = {
            "actions": actions,
            "confidence": 0.8 if actions else 0.0
        }

        # Extract actions
        actions = action_system.extract_actions_from_response(simulated_response)

        return ActionPreviewResponse(
            actions=actions,
            confidence=0.85 if actions else 0.3  # Simulated confidence
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Action preview failed: {str(e)}")

@router.get("/session/{session_id}")
async def get_session_info(
    session_id: str
):
    """Get conversation session information"""
    try:
        # Simple session info for now
        context = {
            "session_id": session_id,
            "message_count": 0,
            "last_message": None,
            "status": "active"
        }

        return {
            "session_id": session_id,
            "total_messages": context.get("total_messages", 0),
            "last_activity": context.get("metadata", {}).get("last_interaction"),
            "status": "active",  # Could be more sophisticated
            "metadata": context.get("metadata", {})
        }

    except Exception as e:
        raise HTTPException(status_code=404, detail="Session not found")

@router.get("/models")
async def list_available_models():
    """List available LLM models"""
    try:
        # Simple model list for now
        models = [
            {"name": "simple-responses", "provider": "innexar", "status": "active"},
            {"name": "basic-chat", "provider": "innexar", "status": "active"}
        ]
        health = {"status": "healthy", "providers": ["innexar"]}

        return {
            "models": models,
            "health": health,
            "total_active": len([m for m in models if m.get("is_active")])
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get models: {str(e)}")

@router.get("/rag/stats")
async def get_rag_stats():
    """Get RAG system statistics"""
    try:
        # Simple stats for now
        stats = {
            "total_documents": 0,
            "total_chunks": 0,
            "vector_dimension": 384,
            "status": "disabled",
            "note": "RAG temporarily disabled for stability"
        }
        return stats

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get RAG stats: {str(e)}")

# Helper functions

def _build_system_prompt(language: str, context: Optional[Dict[str, Any]] = None) -> str:
    """Build system prompt based on language and context"""

    base_prompt = """
    Você é Helena, assistente virtual da Innexar especializada em desenvolvimento de software e soluções tecnológicas.

    DIRETRIZES IMPORTANTES:
    - Seja profissional, amigável e técnica
    - Foque APENAS em assuntos relacionados à Innexar, desenvolvimento de software, SaaS e tecnologia
    - Para outros assuntos, redirecione educadamente para nossos serviços
    - Use português brasileiro quando apropriado
    - Demonstre conhecimento técnico e experiência
    - Seja concisa mas completa nas respostas

    SERVIÇOS DA INNEXAR:
    - Desenvolvimento Web (React, Next.js, Python, Node.js)
    - Aplicativos Mobile (React Native, Flutter)
    - Sistemas SaaS personalizados
    - Consultoria tecnológica
    - ERP e sistemas empresariais
    - Integrações e APIs

    Quando precisar executar ações (criar lead, enviar email, abrir ticket), use formato JSON no final da resposta.
    """

    if context and context.get("user_info"):
        user_info = context["user_info"]
        if user_info.get("name"):
            base_prompt += f"\n\nVocê está conversando com: {user_info['name']}"
        if user_info.get("company"):
            base_prompt += f" (empresa: {user_info['company']})"

    return base_prompt.strip()

def _simulate_action_detection(message: str) -> str:
    """
    Simulate LLM action detection for preview
    In production, this would be done by the actual LLM
    """
    message_lower = message.lower()

    response = f"Analisando: {message}\n\n"

    # Simulate action detection logic
    if "orcamento" in message_lower or "preço" in message_lower:
        response += """
Baseado na sua solicitação de orçamento, vou criar uma oportunidade no sistema.

```json
{
  "type": "create_quote",
  "contact_email": "cliente@exemplo.com",
  "project_description": "Sistema web personalizado solicitado via chat",
  "stage": "qualification"
}
```
"""
    elif "contato" in message_lower or "email" in message_lower:
        response += """
Vou registrar seu contato e enviar um email de boas-vindas.

```json
{
  "type": "create_lead",
  "name": "Nome do Cliente",
  "email": "cliente@exemplo.com",
  "message": "Contato via chat - interessado em serviços"
}
```
"""
    elif "problema" in message_lower or "erro" in message_lower:
        response += """
Detectei que você tem um problema técnico. Vou abrir um ticket de suporte.

```json
{
  "type": "open_ticket",
  "title": "Problema técnico relatado via chat",
  "description": "Cliente reportou problema técnico na conversa",
  "customer_email": "cliente@exemplo.com",
  "priority": "normal",
  "category": "technical_support"
}
```
"""
    else:
        response += "Não detectei necessidade de ações automáticas nesta mensagem."

    return response

async def _log_actions_background(
    actions: List[Dict[str, Any]],
    results: List[Dict[str, Any]],
    session_id: str
):
    """Log actions execution in background"""
    try:
        # Could implement detailed logging here
        print(f"Actions logged for session {session_id}: {len(results)} executed")
    except Exception as e:
        print(f"Failed to log actions: {e}")
