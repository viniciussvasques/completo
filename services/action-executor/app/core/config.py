"""
Configuration for Action Executor
"""
import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # Redis Configuration
    redis_url: str = "redis://localhost:6379/0"
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None

    # Database (for audit logging)
    database_url: str = "postgresql://user:password@localhost/action_executor"

    # Execution Settings
    default_execution_mode: str = "dry_run"
    max_retries: int = 3
    retry_delay: int = 60  # seconds
    execution_timeout: int = 300  # seconds

    # Security
    enable_audit_logging: bool = True
    log_sensitive_data: bool = False  # Never log passwords, tokens, etc.

    # Queue Settings
    queue_name: str = "action_queue"
    max_concurrent_jobs: int = 5

    # Feature Flags
    enable_dry_run: bool = True
    enable_auto_execution: bool = False  # Only enable after thorough testing
    enable_confirmation_required: bool = True

    # Monitoring
    enable_prometheus_metrics: bool = True
    metrics_port: int = 9091

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings(
    redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    database_url=os.getenv("DATABASE_URL", "postgresql://user:password@localhost/action_executor"),
)
