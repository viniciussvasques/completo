"""
Configuration for AI Architecture Migration
"""
import os
from typing import Optional


class MigrationConfig:
    """Configuration for migrating from legacy AI to new architecture"""

    # Feature Flags for Migration
    use_ai_service: bool = False  # Use ai-service instead of call_ai_api
    use_action_executor: bool = False  # Use action-executor instead of direct execution
    enable_action_confirmation: bool = False  # Require user confirmation for actions

    # Service URLs
    ai_service_url: str = "http://ai-service:8000"
    action_executor_url: str = "http://action-executor:8000"

    # Fallback Settings
    fallback_to_legacy: bool = True  # Fall back to old system if new services fail
    log_migration_events: bool = True  # Log migration-related events

    def __init__(self):
        # Load from environment variables
        self.use_ai_service = os.getenv("USE_AI_SERVICE", "false").lower() == "true"
        self.use_action_executor = os.getenv("USE_ACTION_EXECUTOR", "false").lower() == "true"
        self.enable_action_confirmation = os.getenv("ENABLE_ACTION_CONFIRMATION", "false").lower() == "true"

        self.ai_service_url = os.getenv("AI_SERVICE_URL", "http://ai-service:8000")
        self.action_executor_url = os.getenv("ACTION_EXECUTOR_URL", "http://action-executor:8000")

        self.fallback_to_legacy = os.getenv("FALLBACK_TO_LEGACY", "true").lower() == "true"
        self.log_migration_events = os.getenv("LOG_MIGRATION_EVENTS", "true").lower() == "true"

    def should_use_new_architecture(self) -> bool:
        """Check if should use new AI architecture"""
        return self.use_ai_service and self.use_action_executor

    def can_use_partial_new_architecture(self) -> bool:
        """Check if can use partial new architecture (ai-service only)"""
        return self.use_ai_service

    def should_fallback_on_failure(self) -> bool:
        """Check if should fallback to legacy on failure"""
        return self.fallback_to_legacy


# Global migration config
migration_config = MigrationConfig()
