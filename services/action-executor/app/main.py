"""
Action Executor Service - FastAPI Application
"""
import logging
from fastapi import FastAPI
from app.api.routes import router
from app.core.worker import action_worker
from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Action Executor Service",
    description="Queue-based action execution with audit logging and dry-run support",
    version="1.0.0"
)

# Include API routes
app.include_router(router, prefix="/api/v1")

# Global startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Action Executor Service")

    # Start the worker
    try:
        await action_worker.start()
        logger.info("Action worker started successfully")
    except Exception as e:
        logger.error(f"Failed to start action worker: {e}")
        raise

    logger.info("Action Executor Service started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Action Executor Service")

    try:
        await action_worker.stop()
        logger.info("Action worker stopped successfully")
    except Exception as e:
        logger.error(f"Error stopping action worker: {e}")

    logger.info("Action Executor Service shutdown complete")


@app.get("/health")
async def root_health():
    """Root health check"""
    return {"status": "healthy", "service": "action-executor"}
