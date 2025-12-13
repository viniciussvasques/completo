"""
Action executors for different action types
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
from app.models.schemas import Action, ActionExecutionResult, ActionType
from app.core.config import settings

logger = logging.getLogger(__name__)


class ActionExecutor(ABC):
    """Base class for action executors"""

    def __init__(self, action_type: ActionType):
        self.action_type = action_type

    @abstractmethod
    async def execute(self, action: Action, dry_run: bool = True) -> ActionExecutionResult:
        """Execute the action"""
        pass

    @abstractmethod
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Validate action data"""
        pass

    def create_result(self, action: Action, success: bool, result: Optional[Dict[str, Any]] = None,
                     error: Optional[str] = None, dry_run: bool = False) -> ActionExecutionResult:
        """Create execution result"""
        return ActionExecutionResult(
            action_id=action.id,
            success=success,
            result=result,
            error=error,
            dry_run=dry_run
        )


class CreateLeadExecutor(ActionExecutor):
    """Executor for creating leads"""

    def __init__(self):
        super().__init__(ActionType.CREATE_LEAD)

    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Validate lead creation data"""
        required_fields = ['name']
        return all(field in data for field in required_fields)

    async def execute(self, action: Action, dry_run: bool = True) -> ActionExecutionResult:
        """Execute lead creation"""
        try:
            if not self.validate_data(action.data):
                return self.create_result(
                    action, False, error="Missing required fields: name", dry_run=dry_run
                )

            if dry_run:
                # Simulate lead creation
                simulated_lead = {
                    "id": f"lead_{action.id}",
                    "name": action.data["name"],
                    "email": action.data.get("email"),
                    "phone": action.data.get("phone"),
                    "company": action.data.get("company"),
                    "message": action.data.get("message"),
                    "created": True,
                    "dry_run": True
                }

                logger.info(f"DRY RUN: Would create lead for {action.data['name']}")
                return self.create_result(action, True, result=simulated_lead, dry_run=True)

            else:
                # TODO: Integrate with actual CRM backend
                # For now, simulate successful creation
                lead_data = {
                    "id": f"lead_{action.id}",
                    "name": action.data["name"],
                    "email": action.data.get("email"),
                    "phone": action.data.get("phone"),
                    "company": action.data.get("company"),
                    "message": action.data.get("message"),
                    "created_at": action.created_at.isoformat(),
                    "source": "ai_chat"
                }

                logger.info(f"Created lead: {lead_data['name']}")
                return self.create_result(action, True, result=lead_data)

        except Exception as e:
            logger.error(f"Failed to create lead: {e}")
            return self.create_result(action, False, error=str(e), dry_run=dry_run)


class CreateQuoteExecutor(ActionExecutor):
    """Executor for creating quotes"""

    def __init__(self):
        super().__init__(ActionType.CREATE_QUOTE)

    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Validate quote creation data"""
        required_fields = ['project_description']
        return all(field in data for field in required_fields)

    async def execute(self, action: Action, dry_run: bool = True) -> ActionExecutionResult:
        """Execute quote creation"""
        try:
            if not self.validate_data(action.data):
                return self.create_result(
                    action, False, error="Missing required fields: project_description", dry_run=dry_run
                )

            if dry_run:
                simulated_quote = {
                    "id": f"quote_{action.id}",
                    "project_description": action.data["project_description"],
                    "budget_range": action.data.get("budget_range"),
                    "timeline": action.data.get("timeline"),
                    "session_id": action.session_id,
                    "created": True,
                    "dry_run": True
                }

                logger.info(f"DRY RUN: Would create quote for project: {action.data['project_description']}")
                return self.create_result(action, True, result=simulated_quote, dry_run=True)

            else:
                # TODO: Integrate with actual CRM backend
                quote_data = {
                    "id": f"quote_{action.id}",
                    "project_description": action.data["project_description"],
                    "budget_range": action.data.get("budget_range"),
                    "timeline": action.data.get("timeline"),
                    "session_id": action.session_id,
                    "user_id": action.user_id,
                    "created_at": action.created_at.isoformat(),
                    "status": "pending"
                }

                logger.info(f"Created quote: {quote_data['project_description']}")
                return self.create_result(action, True, result=quote_data)

        except Exception as e:
            logger.error(f"Failed to create quote: {e}")
            return self.create_result(action, False, error=str(e), dry_run=dry_run)


class ScheduleMeetingExecutor(ActionExecutor):
    """Executor for scheduling meetings"""

    def __init__(self):
        super().__init__(ActionType.SCHEDULE_MEETING)

    def validate_data(self, data: Dict[str, Any]) -> bool:
        """Validate meeting scheduling data"""
        required_fields = ['contact_id']
        return all(field in data for field in required_fields)

    async def execute(self, action: Action, dry_run: bool = True) -> ActionExecutionResult:
        """Execute meeting scheduling"""
        try:
            if not self.validate_data(action.data):
                return self.create_result(
                    action, False, error="Missing required fields: contact_id", dry_run=dry_run
                )

            if dry_run:
                simulated_meeting = {
                    "id": f"meeting_{action.id}",
                    "contact_id": action.data["contact_id"],
                    "preferred_date": action.data.get("preferred_date"),
                    "topic": action.data.get("topic", "Meeting agendado via IA"),
                    "scheduled": True,
                    "dry_run": True
                }

                logger.info(f"DRY RUN: Would schedule meeting for contact {action.data['contact_id']}")
                return self.create_result(action, True, result=simulated_meeting, dry_run=True)

            else:
                # TODO: Integrate with actual CRM backend
                meeting_data = {
                    "id": f"meeting_{action.id}",
                    "contact_id": action.data["contact_id"],
                    "preferred_date": action.data.get("preferred_date"),
                    "topic": action.data.get("topic", "Meeting agendado via IA"),
                    "user_id": action.user_id,
                    "created_at": action.created_at.isoformat(),
                    "status": "scheduled"
                }

                logger.info(f"Scheduled meeting: {meeting_data['topic']}")
                return self.create_result(action, True, result=meeting_data)

        except Exception as e:
            logger.error(f"Failed to schedule meeting: {e}")
            return self.create_result(action, False, error=str(e), dry_run=dry_run)


# Registry of executors
EXECUTORS = {
    ActionType.CREATE_LEAD: CreateLeadExecutor(),
    ActionType.CREATE_QUOTE: CreateQuoteExecutor(),
    ActionType.SCHEDULE_MEETING: ScheduleMeetingExecutor(),
}


def get_executor(action_type: ActionType) -> Optional[ActionExecutor]:
    """Get executor for action type"""
    return EXECUTORS.get(action_type)
