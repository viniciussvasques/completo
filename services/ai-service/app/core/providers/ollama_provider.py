"""
Ollama provider implementation
"""
import httpx
from typing import Optional
from .base import BaseProvider, ProviderConfig, ProviderResponse


class OllamaProvider(BaseProvider):
    """Ollama local provider"""

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.base_url = config.base_url or "http://localhost:11434"

    async def generate(self, prompt: str, max_tokens: int = 1000,
                      temperature: float = 0.7, **kwargs) -> ProviderResponse:
        """Generate text using Ollama"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.config.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens,
                        }
                    }
                )
                response.raise_for_status()
                data = response.json()

                return ProviderResponse(
                    text=data.get("response", ""),
                    model_used=data.get("model", self.config.model),
                    usage={
                        "eval_count": data.get("eval_count"),
                        "eval_duration": data.get("eval_duration"),
                        "total_duration": data.get("total_duration")
                    }
                )
        except Exception as e:
            self.logger.error(f"Ollama API error: {e}")
            raise

    def is_available(self) -> bool:
        """Check if Ollama is available"""
        try:
            # Simple health check
            import asyncio
            asyncio.run(self._check_availability())
            return True
        except:
            return False

    async def _check_availability(self):
        """Async check for Ollama availability"""
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
