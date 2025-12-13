"""
Database models for AI System
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Conversation(Base):
    """AI Conversations"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, index=True, nullable=False)
    user_id = Column(String(255), index=True)  # External user identifier
    channel = Column(String(50), default="web")  # web, api, widget
    status = Column(String(50), default="active")  # active, closed, archived
    title = Column(String(500))
    session_metadata = Column(JSON, default=dict)
    tags = Column(JSON, default=list)  # List of tags

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_message_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index('idx_conversation_session', 'session_id'),
        Index('idx_conversation_user', 'user_id'),
        Index('idx_conversation_status', 'status'),
        Index('idx_conversation_channel', 'channel'),
    )

class Message(Base):
    """AI Messages"""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String(50), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    session_metadata = Column(JSON, default=dict)  # tokens, model used, etc.
    token_count = Column(Integer, default=0)
    model_used = Column(String(100))  # gpt-4, gemini-1.5-pro, etc.

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    # Indexes
    __table_args__ = (
        Index('idx_message_conversation', 'conversation_id'),
        Index('idx_message_role', 'role'),
        Index('idx_message_created', 'created_at'),
    )

class ModelConfig(Base):
    """LLM Model Configurations"""
    __tablename__ = "model_configs"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(50), nullable=False)  # openai, gemini, anthropic, ollama
    model_name = Column(String(100), nullable=False)  # gpt-4o, gemini-1.5-pro, etc.
    display_name = Column(String(200))
    api_key = Column(Text)  # Encrypted in production
    base_url = Column(String(500))  # For custom endpoints
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)  # Higher = preferred

    # Model parameters
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=4000)
    top_p = Column(Float, default=1.0)
    frequency_penalty = Column(Float, default=0.0)
    presence_penalty = Column(Float, default=0.0)

    # Usage tracking
    total_requests = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    last_used_at = Column(DateTime)

    # Metadata
    capabilities = Column(JSON, default=list)  # ["chat", "embedding", "vision"]
    context_window = Column(Integer, default=4096)
    pricing_per_token = Column(Float, default=0.0)  # USD per 1000 tokens

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index('idx_model_provider', 'provider'),
        Index('idx_model_active', 'is_active'),
        Index('idx_model_priority', 'priority'),
    )

class Document(Base):
    """Documents for RAG"""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(500), nullable=False)
    original_name = Column(String(500))
    file_path = Column(String(1000))
    file_size = Column(Integer)
    mime_type = Column(String(100))

    # Content
    content = Column(Text)
    content_hash = Column(String(64), unique=True)  # SHA256 hash

    # Metadata
    title = Column(String(500))
    description = Column(Text)
    tags = Column(JSON, default=list)
    session_metadata = Column(JSON, default=dict)  # Custom metadata

    # Processing status
    is_processed = Column(Boolean, default=False)
    chunks_count = Column(Integer, default=0)
    processing_error = Column(Text)

    # Source info
    source_type = Column(String(50))  # upload, url, crm_sync
    source_url = Column(String(1000))
    uploaded_by = Column(String(255))

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    processed_at = Column(DateTime)

    # Indexes
    __table_args__ = (
        Index('idx_document_hash', 'content_hash'),
        Index('idx_document_processed', 'is_processed'),
        Index('idx_document_source', 'source_type'),
    )

class ActionLog(Base):
    """Log of executed actions"""
    __tablename__ = "action_logs"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    action_type = Column(String(100), nullable=False)  # create_lead, send_email, etc.
    action_params = Column(JSON)  # Parameters passed to action
    result = Column(JSON)  # Result of action execution
    success = Column(Boolean, default=True)
    error_message = Column(Text)

    # CRM integration
    crm_entity_type = Column(String(50))  # contact, opportunity, activity
    crm_entity_id = Column(Integer)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index('idx_action_conversation', 'conversation_id'),
        Index('idx_action_type', 'action_type'),
        Index('idx_action_success', 'success'),
        Index('idx_action_created', 'created_at'),
    )

async def init_models():
    """Initialize models and create default data"""
    from app.core.database import engine
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy import text

    # Create tables
    async with engine.begin() as conn:
        await conn.execute(text("SET search_path TO crm_ai"))
        await conn.run_sync(Base.metadata.create_all)

    # Create default model configurations if they don't exist
    async with AsyncSession(engine) as session:
        await session.execute(text("SET search_path TO crm_ai"))

        # Check if we have any models configured
        result = await session.execute(text("SELECT COUNT(*) FROM model_configs"))
        count = result.scalar()

        if count == 0:
            # Create default model configs
            default_models = [
                {
                    "provider": "openai",
                    "model_name": "gpt-4o-mini",
                    "display_name": "GPT-4o Mini",
                    "is_active": True,
                    "priority": 10,
                    "temperature": 0.7,
                    "max_tokens": 4000,
                    "capabilities": ["chat"],
                    "context_window": 128000
                },
                {
                    "provider": "gemini",
                    "model_name": "gemini-1.5-flash",
                    "display_name": "Gemini 1.5 Flash",
                    "is_active": True,
                    "priority": 5,
                    "temperature": 0.7,
                    "max_tokens": 4000,
                    "capabilities": ["chat"],
                    "context_window": 1000000
                }
            ]

            for model_data in default_models:
                model = ModelConfig(**model_data)
                session.add(model)

            await session.commit()
            print("✅ Default model configurations created")
