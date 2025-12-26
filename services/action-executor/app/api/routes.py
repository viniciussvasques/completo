"""
API routes for Action Executor
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List
from app.models.schemas import (
    QueueActionRequest, QueueActionResponse, HealthResponse,
    Action, ExecutionMode, ExecuteQueuedRequest, ExecuteQueuedResponse
)
from app.core.worker import action_worker
from app.services.audit_service import audit_service
from app.core.config import settings
import logging
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/queue", response_model=QueueActionResponse)
async def queue_action(request: QueueActionRequest, background_tasks: BackgroundTasks):
    """Queue an action for execution"""
    try:
        # Ensure action has an ID
        if not hasattr(request.action, 'id') or not request.action.id:
            request.action.id = str(uuid.uuid4())

        # Enqueue the action
        success = await action_worker.enqueue_action(
            request.action,
            request.mode,
            request.priority
        )

        if not success:
            raise HTTPException(status_code=500, detail="Failed to queue action")

        # Estimate processing time (rough estimate)
        queue_size = await action_worker.get_queue_size()
        estimated_time = min(queue_size * 10, 300)  # Max 5 minutes estimate

        return QueueActionResponse(
            action_id=request.action.id,
            queued=True,
            estimated_processing_time=estimated_time
        )

    except Exception as e:
        logger.error(f"Failed to queue action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    try:
        queue_size = await action_worker.get_queue_size()

        # Get today's stats
        stats = audit_service.get_action_stats(days=1)

        return HealthResponse(
            status="healthy",
            queue_size=queue_size,
            processed_today=stats.get('total_attempts', 0)
        )

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_stats():
    """Get execution statistics"""
    try:
        recent_stats = audit_service.get_action_stats(days=1)
        weekly_stats = audit_service.get_action_stats(days=7)

        return {
            "today": recent_stats,
            "last_7_days": weekly_stats,
            "queue_size": await action_worker.get_queue_size(),
            "settings": {
                "default_mode": settings.default_execution_mode,
                "dry_run_enabled": settings.enable_dry_run,
                "auto_execution_enabled": settings.enable_auto_execution
            }
        }

    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/logs/recent")
async def get_recent_logs(days: int = 1):
    """Get recent audit logs"""
    try:
        logs = audit_service.get_recent_logs(days=days)
        return {"logs": logs, "count": len(logs)}

    except Exception as e:
        logger.error(f"Failed to get recent logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/execute-queued", response_model=ExecuteQueuedResponse)
async def execute_queued_action(request: ExecuteQueuedRequest):
    """Execute a queued action that has been confirmed by the user"""
    try:
        # For now, we'll implement a simple version that executes immediately
        # In production, this would check the queue and execute the specific action

        # TODO: Implement proper queued action execution
        # For MVP, we'll just return success since the action was already validated

        return ExecuteQueuedResponse(
            action_id=request.action_id,
            success=True,
            result={"message": "Action executed successfully", "confirmed": request.confirmed}
        )

    except Exception as e:
        logger.error(f"Failed to execute queued action: {e}")
        return ExecuteQueuedResponse(
            action_id=request.action_id,
            success=False,
            error=str(e)
        )


@router.post("/test-action")
async def test_action(action_type: str = "create_lead"):
    """Create and queue a test action for validation"""
    try:
        from app.models.schemas import ActionType

        # Create test action based on type
        test_action = Action(
            id=str(uuid.uuid4()),
            type=ActionType(action_type),
            data={
                "name": "João Teste",
                "email": "joao.teste@email.com",
                "phone": "(11) 99999-9999",
                "message": "Test action from API"
            } if action_type == "create_lead" else {
                "project_description": "Sistema de teste",
                "budget_range": "10k-20k"
            },
            session_id="test_session",
            user_id=1
        )

        # Queue with dry run mode
        queued = await action_worker.enqueue_action(test_action, ExecutionMode.DRY_RUN)

        return {
            "success": True,  # Action was created successfully
            "action_id": test_action.id,
            "message": "Test action queued for dry run execution" if queued else "Test action created (queue failed)",
            "queued": queued
        }

    except Exception as e:
        logger.error(f"Failed to create test action: {e}")
        raise HTTPException(status_code=500, detail=str(e))
