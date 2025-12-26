"""
Action execution worker
"""
import asyncio
import json
import logging
from typing import Dict, Any, Optional
import redis.asyncio as redis
from app.models.schemas import Action, ExecutionMode, AuditLogEntry
from app.services.action_executors import get_executor
from app.services.audit_service import audit_service
from app.core.config import settings

logger = logging.getLogger(__name__)


class ActionWorker:
    """Worker for processing action execution queue"""

    def __init__(self):
        self.redis = None
        self.running = False

    async def connect_redis(self):
        """Connect to Redis"""
        try:
            self.redis = redis.Redis.from_url(settings.redis_url)
            await self.redis.ping()
            logger.info("Connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise

    async def enqueue_action(self, action: Action, mode: ExecutionMode = ExecutionMode.DRY_RUN,
                           priority: int = 0) -> bool:
        """Add action to execution queue"""
        try:
            if not self.redis:
                await self.connect_redis()

            # Create queue item with JSON-serializable data
            action_dict = action.dict()
            # Convert datetime objects to ISO strings
            if 'created_at' in action_dict and action_dict['created_at']:
                action_dict['created_at'] = action_dict['created_at'].isoformat()

            queue_item = {
                "action": action_dict,
                "mode": mode.value,
                "priority": priority,
                "queued_at": action.created_at.isoformat()
            }

            # Use Redis sorted set for priority queue
            score = priority  # Higher priority = higher score
            await self.redis.zadd(settings.queue_name, {json.dumps(queue_item): score})

            logger.info(f"Enqueued action {action.id} ({action.type.value}) with priority {priority}")
            return True

        except Exception as e:
            logger.error(f"Failed to enqueue action {action.id}: {e}")
            return False

    async def get_queue_size(self) -> int:
        """Get current queue size"""
        try:
            if not self.redis:
                await self.connect_redis()
            return await self.redis.zcard(settings.queue_name)
        except Exception:
            return 0

    async def process_queue(self):
        """Process actions from queue"""
        if not self.redis:
            await self.connect_redis()

        logger.info("Starting action queue processing")

        while self.running:
            try:
                # Get highest priority item (highest score)
                result = await self.redis.zpopmax(settings.queue_name)
                if not result:
                    # No items in queue, wait before checking again
                    await asyncio.sleep(1)
                    continue

                queue_item = json.loads(result[0][0])
                action_data = queue_item["action"]
                mode = ExecutionMode(queue_item["mode"])

                # Reconstruct Action object
                action = Action(**action_data)

                logger.info(f"Processing action {action.id} ({action.type.value}) in mode {mode.value}")

                # Execute action
                await self._execute_action(action, mode)

            except Exception as e:
                logger.error(f"Error processing queue item: {e}")
                await asyncio.sleep(5)  # Wait before retrying

    async def _execute_action(self, action: Action, mode: ExecutionMode):
        """Execute a single action"""
        try:
            # Get appropriate executor
            executor = get_executor(action.type)
            if not executor:
                error_msg = f"No executor available for action type: {action.type.value}"
                logger.error(error_msg)
                await self._log_execution(action, mode, False, error=error_msg)
                return

            # Determine if dry run
            dry_run = (mode == ExecutionMode.DRY_RUN)

            # Execute action
            result = await executor.execute(action, dry_run=dry_run)

            # Log execution
            await self._log_execution(action, mode, result.success,
                                    result=result.result, error=result.error)

            if result.success:
                logger.info(f"Successfully executed action {action.id}")
            else:
                logger.warning(f"Failed to execute action {action.id}: {result.error}")

        except Exception as e:
            logger.error(f"Unexpected error executing action {action.id}: {e}")
            await self._log_execution(action, mode, False, error=str(e))

    async def _log_execution(self, action: Action, mode: ExecutionMode, success: bool,
                           result: Optional[Dict[str, Any]] = None, error: Optional[str] = None):
        """Log execution attempt"""
        try:
            # Create audit entry
            audit_entry = AuditLogEntry(
                id=f"audit_{action.id}",
                action_id=action.id,
                action_type=action.type,
                session_id=action.session_id,
                user_id=action.user_id,
                mode=mode,
                success=success,
                error=error,
                result_summary=json.dumps(result) if result else None
            )

            # Log to audit service
            audit_service.log_execution_attempt(audit_entry)

        except Exception as e:
            logger.error(f"Failed to log execution: {e}")

    async def start(self):
        """Start the worker"""
        self.running = True
        logger.info("Starting Action Worker")

        try:
            await self.connect_redis()

            # Start queue processing in background
            asyncio.create_task(self.process_queue())

            logger.info("Action Worker started successfully")

        except Exception as e:
            logger.error(f"Failed to start worker: {e}")
            self.running = False
            raise

    async def stop(self):
        """Stop the worker"""
        logger.info("Stopping Action Worker")
        self.running = False

        if self.redis:
            await self.redis.close()


# Global worker instance
action_worker = ActionWorker()
