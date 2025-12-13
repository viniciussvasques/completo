"""
Client for Action Executor Service
"""
import httpx
import os
import uuid
from typing import Dict, Any, Optional
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class Action(BaseModel):
    """Action model for queueing"""
    id: str
    type: str
    data: Dict[str, Any]
    session_id: Optional[str] = None
    user_id: Optional[int] = None


class ActionExecutorClient:
    """Client for communicating with the action-executor microservice"""

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or os.getenv("ACTION_EXECUTOR_URL", "http://action-executor:8000")
        self.timeout = httpx.Timeout(15.0)  # 15 second timeout for queue operations

    async def queue_action(self, action_type: str, data: Dict[str, Any],
                          session_id: Optional[str] = None, user_id: Optional[int] = None,
                          mode: str = "dry_run", priority: int = 0) -> Dict[str, Any]:
        """Queue an action for execution"""
        try:
            action = Action(
                id=str(uuid.uuid4()),
                type=action_type,
                data=data,
                session_id=session_id,
                user_id=user_id
            )

            request_data = {
                "action": action.dict(),
                "mode": mode,
                "priority": priority
            }

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/queue",
                    json=request_data
                )
                response.raise_for_status()

                result = response.json()

                # Log successful queue
                logger.info(f"Action queued: {action_type} ({action.id}) - mode: {mode}")

                return result

        except httpx.HTTPError as e:
            logger.error(f"Action Executor HTTP error: {e}")
            raise
        except Exception as e:
            logger.error(f"Action Executor error: {e}")
            raise

    async def health_check(self) -> Dict[str, Any]:
        """Check action-executor health"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/api/v1/health")
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Action Executor health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}

    async def get_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/api/v1/stats")
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {"error": str(e)}

    async def execute_queued_action(self, queue_id: str, action_id: str) -> Dict[str, Any]:
        """Execute a queued action that was previously confirmed"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/execute-queued",
                    json={
                        "queue_id": queue_id,
                        "action_id": action_id,
                        "confirmed": True
                    }
                )
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Failed to execute queued action: {e}")
            raise

    def is_available(self) -> bool:
        """Check if action-executor is available"""
        try:
            import asyncio
            result = asyncio.run(self.health_check())
            return result.get("status") == "healthy"
        except Exception:
            return False


# Global client instance
action_executor_client = ActionExecutorClient()
