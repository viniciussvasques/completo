"""
Admin API Routes
Endpoints for managing LLM models, configurations, and system administration
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.models import ModelConfig
from app.llm.selector import LLMSelector
from app.rag.rag_engine import RAGEngine

router = APIRouter()

# Pydantic models
class ModelConfigCreate(BaseModel):
    provider: str = Field(..., description="LLM provider (openai, gemini, anthropic, ollama)")
    model_name: str = Field(..., description="Model name/identifier")
    display_name: str = Field("", description="Human-readable name")
    api_key: Optional[str] = Field(None, description="API key (encrypted in production)")
    base_url: Optional[str] = Field(None, description="Custom base URL")
    is_active: bool = Field(True, description="Whether model is active")
    priority: int = Field(0, description="Priority (higher = preferred)")
    temperature: float = Field(0.7, min=0.0, max=2.0, description="Temperature setting")
    max_tokens: int = Field(4000, min=1, max=32000, description="Max tokens per request")
    top_p: Optional[float] = Field(1.0, min=0.0, max=1.0)
    frequency_penalty: Optional[float] = Field(0.0, min=-2.0, max=2.0)
    presence_penalty: Optional[float] = Field(0.0, min=-2.0, max=2.0)
    capabilities: List[str] = Field(default_factory=lambda: ["chat"], description="Model capabilities")
    context_window: int = Field(4096, description="Context window size")

class ModelConfigUpdate(BaseModel):
    display_name: Optional[str] = None
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    is_active: Optional[bool] = None
    priority: Optional[int] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    top_p: Optional[float] = None
    frequency_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    capabilities: Optional[List[str]] = None
    context_window: Optional[int] = None

class DocumentUpload(BaseModel):
    content: str = Field(..., min_length=10, description="Document content")
    filename: str = Field(..., description="Original filename")
    title: Optional[str] = Field(None, description="Document title")
    tags: List[str] = Field(default_factory=list, description="Document tags")
    source: str = Field("admin_upload", description="Document source")

@router.get("/models")
async def list_models(
    db: AsyncSession = Depends(get_db),
    llm_selector: LLMSelector = Depends()
):
    """List all configured LLM models"""
    try:
        # Get models from database
        result = await db.execute(
            "SELECT * FROM crm_ai.model_configs ORDER BY priority DESC, provider, model_name"
        )
        models = result.fetchall()

        # Get health status
        health = await llm_selector.get_provider_health()

        model_list = []
        for model in models:
            model_dict = dict(model)
            provider_key = f"{model.provider}/{model.model_name}"

            # Add health info
            model_dict["health"] = health.get(provider_key, {})

            model_list.append(model_dict)

        return {
            "models": model_list,
            "total": len(model_list),
            "active_count": sum(1 for m in model_list if m.get("is_active"))
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")

@router.post("/models", status_code=201)
async def create_model(
    model: ModelConfigCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new LLM model configuration"""
    try:
        # Check if model already exists
        existing = await db.execute(
            "SELECT id FROM crm_ai.model_configs WHERE provider = $1 AND model_name = $2",
            (model.provider, model.model_name)
        )

        if existing.fetchone():
            raise HTTPException(
                status_code=409,
                detail=f"Model {model.provider}/{model.model_name} already exists"
            )

        # Create new model config
        result = await db.execute("""
            INSERT INTO crm_ai.model_configs (
                provider, model_name, display_name, api_key, base_url, is_active,
                priority, temperature, max_tokens, top_p, frequency_penalty,
                presence_penalty, capabilities, context_window, created_at, updated_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, NOW(), NOW())
            RETURNING id
        """, (
            model.provider, model.model_name, model.display_name, model.api_key,
            model.base_url, model.is_active, model.priority, model.temperature,
            model.max_tokens, model.top_p, model.frequency_penalty, model.presence_penalty,
            model.capabilities, model.context_window
        ))

        model_id = result.fetchone()[0]
        await db.commit()

        return {
            "id": model_id,
            "message": f"Model {model.provider}/{model.model_name} created successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create model: {str(e)}")

@router.get("/models/{model_id}")
async def get_model(
    model_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get specific model configuration"""
    try:
        result = await db.execute(
            "SELECT * FROM crm_ai.model_configs WHERE id = $1",
            (model_id,)
        )

        model = result.fetchone()
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")

        return dict(model)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model: {str(e)}")

@router.put("/models/{model_id}")
async def update_model(
    model_id: int,
    updates: ModelConfigUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update model configuration"""
    try:
        # Check if model exists
        existing = await db.execute(
            "SELECT id FROM crm_ai.model_configs WHERE id = $1",
            (model_id,)
        )

        if not existing.fetchone():
            raise HTTPException(status_code=404, detail="Model not found")

        # Build update query
        update_fields = []
        values = []
        param_count = 1

        update_data = updates.dict(exclude_unset=True)
        for field, value in update_data.items():
            if field in ['capabilities']:  # JSON fields
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
            else:
                update_fields.append(f"{field} = ${param_count}")
                values.append(value)
            param_count += 1

        if not update_fields:
            raise HTTPException(status_code=400, detail="No fields to update")

        values.append(model_id)  # WHERE clause

        query = f"""
            UPDATE crm_ai.model_configs
            SET {', '.join(update_fields)}, updated_at = NOW()
            WHERE id = ${param_count}
        """

        await db.execute(query, values)
        await db.commit()

        return {"message": f"Model {model_id} updated successfully"}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update model: {str(e)}")

@router.delete("/models/{model_id}")
async def delete_model(
    model_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete model configuration"""
    try:
        result = await db.execute(
            "DELETE FROM crm_ai.model_configs WHERE id = $1 RETURNING provider, model_name",
            (model_id,)
        )

        deleted = result.fetchone()
        if not deleted:
            raise HTTPException(status_code=404, detail="Model not found")

        await db.commit()

        return {
            "message": f"Model {deleted[0]}/{deleted[1]} deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete model: {str(e)}")

@router.post("/models/test/{model_id}")
async def test_model(
    model_id: int,
    db: AsyncSession = Depends(get_db),
    llm_selector: LLMSelector = Depends()
):
    """Test a model configuration"""
    try:
        # Get model config
        result = await db.execute(
            "SELECT * FROM crm_ai.model_configs WHERE id = $1",
            (model_id,)
        )

        model = result.fetchone()
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")

        # Test the model
        test_message = "Olá, esta é uma mensagem de teste. Responda apenas 'Teste bem-sucedido'."

        # Force use of this specific model
        llm_selector.providers = {}  # Clear other providers for test
        provider_key = f"{model.provider}/{model.model_name}"
        llm_selector.providers[provider_key] = {
            "config": model,
            "last_used": 0,
            "error_count": 0,
            "consecutive_errors": 0
        }

        response = await llm_selector.generate_response([{"role": "user", "content": test_message}])

        return {
            "success": True,
            "model": f"{model.provider}/{model.model_name}",
            "response": response.content[:100] + "..." if len(response.content) > 100 else response.content,
            "tokens_used": response.tokens_used,
            "response_time": response.metadata.get("response_time", 0)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.post("/documents")
async def upload_document(
    doc: DocumentUpload,
    rag_engine: RAGEngine = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """Upload document to RAG system"""
    try:
        # Add to RAG system
        result = await rag_engine.add_document(
            content=doc.content,
            metadata={
                "filename": doc.filename,
                "title": doc.title,
                "tags": doc.tags,
                "source": doc.source,
                "uploaded_by": "admin_api"
            }
        )

        # Also save metadata to database
        await db.execute("""
            INSERT INTO crm_ai.documents (
                filename, original_name, content, title, tags, source, uploaded_by,
                is_processed, chunks_count, created_at, updated_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, NOW(), NOW())
        """, (
            doc.filename, doc.filename, doc.content[:1000],  # Store preview
            doc.title, doc.tags, doc.source, "admin_api",
            True, result.get("chunks_created", 0)
        ))

        await db.commit()

        return {
            "success": True,
            "document_id": result.get("document_id"),
            "chunks_created": result.get("chunks_created"),
            "message": f"Document '{doc.filename}' processed and added to RAG system"
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to upload document: {str(e)}")

@router.get("/documents")
async def list_documents(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """List uploaded documents"""
    try:
        result = await db.execute("""
            SELECT id, filename, title, tags, source, created_at, chunks_count
            FROM crm_ai.documents
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
        """, (limit, skip))

        documents = result.fetchall()

        return {
            "documents": [dict(doc) for doc in documents],
            "total": len(documents),
            "skip": skip,
            "limit": limit
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")

@router.get("/stats")
async def get_system_stats(
    db: AsyncSession = Depends(get_db),
    rag_engine: RAGEngine = Depends(),
    llm_selector: LLMSelector = Depends()
):
    """Get comprehensive system statistics"""
    try:
        # Conversation stats
        conv_result = await db.execute("""
            SELECT
                COUNT(*) as total_conversations,
                COUNT(CASE WHEN status = 'active' THEN 1 END) as active_conversations,
                SUM((metadata->>'total_messages')::int) as total_messages
            FROM crm_ai.conversations
        """)
        conv_stats = dict(conv_result.fetchone())

        # Model stats
        model_result = await db.execute("""
            SELECT
                COUNT(*) as total_models,
                COUNT(CASE WHEN is_active THEN 1 END) as active_models,
                SUM(total_requests) as total_requests,
                SUM(total_tokens) as total_tokens
            FROM crm_ai.model_configs
        """)
        model_stats = dict(model_result.fetchone())

        # Document stats
        doc_result = await db.execute("""
            SELECT
                COUNT(*) as total_documents,
                SUM(chunks_count) as total_chunks
            FROM crm_ai.documents
        """)
        doc_stats = dict(doc_result.fetchone())

        # Action stats
        action_result = await db.execute("""
            SELECT
                COUNT(*) as total_actions,
                COUNT(CASE WHEN success THEN 1 END) as successful_actions
            FROM crm_ai.action_logs
        """)
        action_stats = dict(action_result.fetchone())

        # RAG stats
        rag_stats = await rag_engine.get_rag_stats()

        # LLM health
        llm_health = await llm_selector.get_provider_health()

        return {
            "conversations": conv_stats,
            "models": model_stats,
            "documents": doc_stats,
            "actions": action_stats,
            "rag": rag_stats,
            "llm_health": llm_health,
            "timestamp": "2024-01-01T00:00:00Z"  # Would be dynamic
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")

@router.post("/maintenance/reindex")
async def reindex_documents(
    rag_engine: RAGEngine = Depends()
):
    """Reindex all documents in RAG system"""
    try:
        result = await rag_engine.reindex_documents()
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reindexing failed: {str(e)}")

@router.post("/maintenance/optimize")
async def optimize_system(
    rag_engine: RAGEngine = Depends()
):
    """Run system optimization tasks"""
    try:
        result = await rag_engine.optimize_vector_store()

        return {
            "success": True,
            "message": "System optimization completed",
            "details": result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")
