"""
Schemas for Action Executor
"""
from pydantic import BaseModel, Field, validator
from typing import Dict, Any, Optional, List
from enum import Enum
from datetime import datetime


class ExecutionMode(str, Enum):
    DRY_RUN = "dry_run"
    REQUIRE_CONFIRMATION = "require_confirmation"
    AUTO = "auto"


class ActionType(str, Enum):
    CREATE_LEAD = "create_lead"
    CREATE_QUOTE = "create_quote"
    SCHEDULE_MEETING = "schedule_meeting"
    UPDATE_LEAD = "update_lead"
    CREATE_OPPORTUNITY = "create_opportunity"


class Action(BaseModel):
    """Action to be executed"""
    id: str = Field(..., description="Unique action ID")
    type: ActionType = Field(..., description="Action type")
    data: Dict[str, Any] = Field(..., description="Action parameters")
    session_id: Optional[str] = Field(None, description="Session that generated this action")
    user_id: Optional[int] = Field(None, description="User who triggered this action")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('data')
    def validate_action_data(cls, v, values):
        """Validate action data based on type"""
        action_type = values.get('type')
        if not action_type:
            return v

        if action_type == ActionType.CREATE_LEAD:
            required = ['name']
            if not all(k in v for k in required):
                raise ValueError(f"CREATE_LEAD requires: {required}")

        elif action_type == ActionType.CREATE_QUOTE:
            required = ['project_description']
            if not all(k in v for k in required):
                raise ValueError(f"CREATE_QUOTE requires: {required}")

        elif action_type == ActionType.SCHEDULE_MEETING:
            required = ['contact_id']
            if not all(k in v for k in required):
                raise ValueError(f"SCHEDULE_MEETING requires: {required}")

        return v


class ActionExecutionRequest(BaseModel):
    """Request to execute an action"""
    action: Action
    mode: ExecutionMode = Field(ExecutionMode.DRY_RUN, description="Execution mode")
    force_execute: bool = Field(False, description="Force execution even in dry-run mode")


class ActionExecutionResult(BaseModel):
    """Result of action execution"""
    action_id: str
    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    executed_at: datetime = Field(default_factory=datetime.utcnow)
    dry_run: bool = Field(False, description="Whether this was a dry run")


class AuditLogEntry(BaseModel):
    """Audit log entry for action attempts"""
    id: str
    action_id: str
    action_type: ActionType
    session_id: Optional[str]
    user_id: Optional[int]
    mode: ExecutionMode
    success: bool
    error: Optional[str] = None
    result_summary: Optional[str] = None
    executed_at: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        data = self.dict()
        data['executed_at'] = data['executed_at'].isoformat()
        return data


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    queue_size: int
    processed_today: int
    version: str = "1.0.0"


class QueueActionRequest(BaseModel):
    """Request to queue an action for execution"""
    action: Action
    mode: ExecutionMode = ExecutionMode.DRY_RUN
    priority: int = Field(0, description="Queue priority (higher = more urgent)")


class QueueActionResponse(BaseModel):
    """Response after queuing an action"""
    action_id: str
    queued: bool
    estimated_processing_time: Optional[int] = None  # seconds


class ExecuteQueuedRequest(BaseModel):
    """Request to execute a queued action"""
    queue_id: str
    action_id: str
    confirmed: bool = True


class ExecuteQueuedResponse(BaseModel):
    """Response after executing a queued action"""
    action_id: str
    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
