"""
Health check routes
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import time

from app.core.database import get_db, check_db_health
from app.llm.selector import LLMSelector

router = APIRouter()

@router.get("/")
async def health_check(
    db: AsyncSession = Depends(get_db)
):
    """Basic health check"""
    try:
        # Check database
        db_health = await check_db_health()

        return {
            "status": "healthy" if db_health["status"] == "healthy" else "unhealthy",
            "timestamp": time.time(),
            "version": "1.0.0",
            "service": "innexar-ai-system",
            "database": db_health
        }

    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": time.time(),
            "error": str(e)
        }

@router.get("/ready")
async def readiness_check(
    db: AsyncSession = Depends(get_db)
):
    """Readiness probe - checks if service can handle requests"""
    try:
        db_health = await check_db_health()

        if db_health["status"] == "healthy":
            return {
                "status": "ready",
                "database": "connected",
                "timestamp": time.time()
            }
        else:
            return {
                "status": "not ready",
                "database": db_health["status"],
                "timestamp": time.time()
            }

    except Exception as e:
        return {
            "status": "not ready",
            "error": str(e),
            "timestamp": time.time()
        }

@router.get("/live")
async def liveness_check():
    """Liveness probe - checks if service is running"""
    return {
        "status": "alive",
        "timestamp": time.time()
    }

@router.get("/detailed")
async def detailed_health(
    db: AsyncSession = Depends(get_db)
):
    """Detailed health check with all components"""
    try:
        health = {
            "status": "healthy",
            "timestamp": time.time(),
            "components": {}
        }

        # Database health
        db_health = await check_db_health()
        health["components"]["database"] = db_health

        # Update overall status
        if db_health["status"] != "healthy":
            health["status"] = "degraded"

        # LLM health (basic check)
        try:
            health["components"]["llm"] = {
                "status": "disabled",
                "note": "LLM health check disabled for startup"
            }
        except Exception as e:
            health["components"]["llm"] = {
                "status": "error",
                "error": str(e)
            }
            health["status"] = "degraded"

        # Vector store health - disabled for now
        try:
            health["components"]["vector_store"] = {
                "status": "disabled",
                "note": "Vector store health check disabled for startup"
            }
        except Exception as e:
            health["components"]["vector_store"] = {
                "status": "error",
                "error": str(e)
            }
            health["status"] = "degraded"

        # Conversation stats
        try:
            conv_result = await db.execute("""
                SELECT COUNT(*) as total FROM crm_ai.conversations
            """)
            conv_count = conv_result.scalar()
            health["components"]["conversations"] = {
                "status": "healthy",
                "total_conversations": conv_count
            }
        except Exception as e:
            health["components"]["conversations"] = {
                "status": "error",
                "error": str(e)
            }

        return health

    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": time.time(),
            "error": str(e)
        }
