"""
Database configuration for AI System
Uses same PostgreSQL instance as CRM but with separate schema
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import text
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Create async engine
engine = create_async_engine(
    settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
    echo=settings.debug,
    pool_size=10,
    max_overflow=20,
)

# Create session factory
async_session_factory = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

class Base(DeclarativeBase):
    """Base class for all models"""
    pass

async def init_database():
    """Initialize database connection and create schema if needed"""
    try:
        async with engine.begin() as conn:
            # Create schema if it doesn't exist
            await conn.execute(text("CREATE SCHEMA IF NOT EXISTS crm_ai"))

            # Set search path to our schema
            await conn.execute(text("SET search_path TO crm_ai"))

            # Create all tables
            await conn.run_sync(Base.metadata.create_all)

        logger.info("✅ Database initialized with schema 'crm_ai'")

    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        raise

async def get_db() -> AsyncSession:
    """Get database session"""
    async with async_session_factory() as session:
        try:
            # Ensure we're in the correct schema
            await session.execute(text("SET search_path TO crm_ai"))
            yield session
        finally:
            await session.close()

async def get_crm_db() -> AsyncSession:
    """Get database session for CRM schema access"""
    async with async_session_factory() as session:
        try:
            # Switch to CRM schema for reading/writing CRM data
            await session.execute(text("SET search_path TO crm_core"))
            yield session
        finally:
            await session.close()

async def check_db_health() -> dict:
    """Check database health"""
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1 as health_check"))
            row = result.fetchone()
            return {
                "status": "healthy",
                "schema": "crm_ai",
                "connection": "ok" if row else "failed"
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
