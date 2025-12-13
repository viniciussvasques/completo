"""
Client for AI Service (ai-service microservice)
"""
import httpx
import os
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class AIServiceClient:
    """Client for communicating with the ai-service microservice"""

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or os.getenv("AI_SERVICE_URL", "http://ai-service:8000")
        self.timeout = httpx.Timeout(30.0)  # 30 second timeout

    async def chat(self, message: str, context: Optional[Dict[str, Any]] = None,
                   session_id: Optional[str] = None, force_low_temp: bool = False,
                   provider: Optional[str] = None, max_tokens: int = 1000) -> Dict[str, Any]:
        """Send chat request to ai-service"""
        try:
            request_data = {
                "message": message,
                "context": context,
                "session_id": session_id,
                "force_low_temp": force_low_temp,
                "max_tokens": max_tokens
            }

            if provider:
                request_data["provider"] = provider

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/chat",
                    json=request_data
                )
                response.raise_for_status()

                result = response.json()

                # Log successful call
                logger.info(f"AI Service call successful - model: {result.get('model_used', 'unknown')}")

                return result

        except httpx.HTTPError as e:
            logger.error(f"AI Service HTTP error: {e}")
            raise
        except Exception as e:
            logger.error(f"AI Service error: {e}")
            raise

    async def parse_actions(self, text: str) -> Dict[str, Any]:
        """Parse actions from text using ai-service"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/parse-actions",
                    json={"text": text}
                )
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Action parsing error: {e}")
            raise

    async def health_check(self) -> Dict[str, Any]:
        """Check ai-service health"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/api/v1/health")
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"AI Service health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}

    def is_available(self) -> bool:
        """Check if ai-service is available"""
        try:
            # Synchronous health check for availability
            import asyncio
            result = asyncio.run(self.health_check())
            return result.get("status") == "healthy"
        except Exception:
            return False


# Global client instance
ai_service_client = AIServiceClient()
