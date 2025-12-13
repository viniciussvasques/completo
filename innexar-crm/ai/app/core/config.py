"""
Configuration settings for Innexar AI System
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import validator

class Settings(BaseSettings):
    """Application settings"""

    # Application
    app_name: str = "Innexar AI System"
    debug: bool = False
    version: str = "1.0.0"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS
    cors_origins: List[str] = ["*"]

    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # Database
    database_url: str = "postgresql://user:pass@localhost:5432/crm"
    db_schema: str = "crm_ai"

    # LLM Providers
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"

    # Vector Database
    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "innexar_docs"

    # CRM Integration
    crm_api_url: str = "http://crm-backend:8000"
    crm_api_token: Optional[str] = None

    # Email
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_pass: Optional[str] = None
    smtp_from: str = "noreply@innexar.app"

    # Redis (optional)
    redis_url: Optional[str] = None

    # Security
    jwt_secret: str = "change-this-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # RAG Settings
    rag_chunk_size: int = 1000
    rag_chunk_overlap: int = 200
    rag_top_k: int = 5
    rag_similarity_threshold: float = 0.7

    # Conversation Settings
    max_conversation_history: int = 50
    conversation_timeout_hours: int = 24

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window_minutes: int = 15

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False

# Create global settings instance
settings = Settings()

# Environment variable overrides
settings.database_url = os.getenv("DATABASE_URL", settings.database_url)
settings.qdrant_url = os.getenv("QDRANT_URL", settings.qdrant_url)
settings.crm_api_url = os.getenv("CRM_API_URL", settings.crm_api_url)
settings.redis_url = os.getenv("REDIS_URL", settings.redis_url)

# API Keys
settings.openai_api_key = os.getenv("OPENAI_API_KEY")
settings.gemini_api_key = os.getenv("GEMINI_API_KEY")
settings.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

# CRM Token
settings.crm_api_token = os.getenv("CRM_API_TOKEN")

# Email
settings.smtp_user = os.getenv("SMTP_USER")
settings.smtp_pass = os.getenv("SMTP_PASS")

# Debug mode
settings.debug = os.getenv("DEBUG", "false").lower() == "true"
