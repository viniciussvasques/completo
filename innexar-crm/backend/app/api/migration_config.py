"""
API endpoints for managing AI architecture migration configuration
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.user import User
from app.api.dependencies import get_current_user, get_user_role_str
from app.core.migration_config import migration_config
from app.services.ai_service_client import ai_service_client
from app.services.action_executor_client import action_executor_client
from pydantic import BaseModel
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/migration", tags=["migration-config"])


class MigrationConfigUpdate(BaseModel):
    """Update migration configuration"""
    use_ai_service: bool = None
    use_action_executor: bool = None
    enable_action_confirmation: bool = None
    fallback_to_legacy: bool = None


class MigrationStatus(BaseModel):
    """Migration status response"""
    use_ai_service: bool
    use_action_executor: bool
    enable_action_confirmation: bool
    ai_service_available: bool
    action_executor_available: bool
    can_use_new_architecture: bool
    can_use_partial_new_architecture: bool


@router.get("/status", response_model=MigrationStatus)
async def get_migration_status(
    current_user: User = Depends(get_current_user)
):
    """Get current migration status"""
    # Only admins can see migration status
    if not get_user_role_str(current_user) == "admin":
        raise HTTPException(status_code=403, detail="Only admins can access migration status")

    return MigrationStatus(
        use_ai_service=migration_config.use_ai_service,
        use_action_executor=migration_config.use_action_executor,
        enable_action_confirmation=migration_config.enable_action_confirmation,
        ai_service_available=ai_service_client.is_available(),
        action_executor_available=action_executor_client.is_available(),
        can_use_new_architecture=migration_config.should_use_new_architecture(),
        can_use_partial_new_architecture=migration_config.can_use_partial_new_architecture()
    )


@router.patch("/config")
async def update_migration_config(
    config: MigrationConfigUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update migration configuration (admin only)"""
    if not get_user_role_str(current_user) == "admin":
        raise HTTPException(status_code=403, detail="Only admins can update migration config")

    # Update configuration
    updates = config.dict(exclude_unset=True)

    for key, value in updates.items():
        if hasattr(migration_config, key):
            setattr(migration_config, key, value)
            logger.info(f"Migration config updated: {key} = {value}")

    return {
        "message": "Migration configuration updated",
        "updated_fields": list(updates.keys()),
        "new_status": await get_migration_status(current_user)
    }


@router.post("/test-services")
async def test_services(
    current_user: User = Depends(get_current_user)
):
    """Test availability of new services"""
    if not get_user_role_str(current_user) == "admin":
        raise HTTPException(status_code=403, detail="Only admins can test services")

    results = {}

    # Test AI Service
    try:
        ai_health = await ai_service_client.health_check()
        results["ai_service"] = {
            "available": True,
            "status": ai_health.get("status"),
            "providers": ai_health.get("providers_available", [])
        }
    except Exception as e:
        results["ai_service"] = {
            "available": False,
            "error": str(e)
        }

    # Test Action Executor
    try:
        executor_health = await action_executor_client.health_check()
        executor_stats = await action_executor_client.get_stats()
        results["action_executor"] = {
            "available": True,
            "status": executor_health.get("status"),
            "queue_size": executor_health.get("queue_size", 0),
            "processed_today": executor_health.get("processed_today", 0)
        }
    except Exception as e:
        results["action_executor"] = {
            "available": False,
            "error": str(e)
        }

    return {
        "service_tests": results,
        "migration_ready": all(r.get("available", False) for r in results.values())
    }


@router.post("/enable-new-architecture")
async def enable_new_architecture(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Enable the new AI architecture (admin only, with safety checks)"""
    if not get_user_role_str(current_user) == "admin":
        raise HTTPException(status_code=403, detail="Only admins can enable new architecture")

    # First test services
    test_result = await test_services(current_user)

    if not test_result["migration_ready"]:
        raise HTTPException(
            status_code=400,
            detail="Services not ready for migration. Check service_tests for details."
        )

    # Enable new architecture
    migration_config.use_ai_service = True
    migration_config.use_action_executor = True
    migration_config.enable_action_confirmation = True  # Safe default

    logger.info(f"New AI architecture enabled by admin {current_user.id}")

    return {
        "message": "New AI architecture enabled successfully",
        "status": await get_migration_status(current_user),
        "recommendations": [
            "Monitor logs for the first 24 hours",
            "Test chat functionality with different scenarios",
            "Check action execution queue status",
            "Have rollback plan ready if needed"
        ]
    }
