"""
Base provider interface and common functionality
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
import time

logger = logging.getLogger(__name__)


class ProviderConfig:
    """Configuration for a provider"""
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None,
                 model: str = "gpt-3.5-turbo", **kwargs):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.kwargs = kwargs


class ProviderResponse:
    """Standardized response from any provider"""
    def __init__(self, text: str, model_used: str, usage: Optional[Dict[str, Any]] = None,
                 latency: Optional[float] = None, error: Optional[str] = None):
        self.text = text
        self.model_used = model_used
        self.usage = usage or {}
        self.latency = latency
        self.error = error


class BaseProvider(ABC):
    """Abstract base class for LLM providers"""

    def __init__(self, config: ProviderConfig):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    async def generate(self, prompt: str, max_tokens: int = 1000,
                      temperature: float = 0.7, **kwargs) -> ProviderResponse:
        """Generate text from prompt"""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available"""
        pass

    async def generate_with_timing(self, prompt: str, max_tokens: int = 1000,
                                  temperature: float = 0.7, **kwargs) -> ProviderResponse:
        """Generate with latency tracking"""
        start_time = time.time()
        try:
            response = await self.generate(prompt, max_tokens, temperature, **kwargs)
            response.latency = time.time() - start_time
            return response
        except Exception as e:
            self.logger.error(f"Error generating with {self.__class__.__name__}: {e}")
            return ProviderResponse(
                text="",
                model_used=self.config.model,
                latency=time.time() - start_time,
                error=str(e)
            )
