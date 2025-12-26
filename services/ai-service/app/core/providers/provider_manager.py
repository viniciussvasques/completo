"""
Provider manager to handle multiple LLM providers
"""
import os
from typing import Optional, Dict, Any, List
from .base import BaseProvider, ProviderConfig, ProviderResponse
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .google_provider import GoogleProvider
from .ollama_provider import OllamaProvider
from .groq_provider import GroqProvider
from app.schemas.chat import Provider
from ..config import settings
import logging

logger = logging.getLogger(__name__)


class ProviderManager:
    """Manages multiple LLM providers"""

    def __init__(self):
        self.providers: Dict[str, BaseProvider] = {}
        self._load_providers()

    def _load_providers(self):
        """Load all configured providers"""
        # OpenAI
        if settings.openai_api_key:
            self.providers[Provider.OPENAI] = OpenAIProvider(
                ProviderConfig(
                    api_key=settings.openai_api_key,
                    model="gpt-4o-mini"  # Default to cost-effective model
                )
            )

        # Anthropic
        if settings.anthropic_api_key:
            self.providers[Provider.ANTHROPIC] = AnthropicProvider(
                ProviderConfig(
                    api_key=settings.anthropic_api_key,
                    model="claude-3-haiku-20240307"
                )
            )

        # Google
        if settings.google_api_key:
            self.providers[Provider.GOOGLE] = GoogleProvider(
                ProviderConfig(
                    api_key=settings.google_api_key,
                    model="gemini-1.5-flash"
                )
            )

        # Groq
        if settings.groq_api_key:
            logger.info(f"Loading Groq provider with key: {settings.groq_api_key[:10]}...")
            self.providers[Provider.GROQ] = GroqProvider(
                ProviderConfig(
                    api_key=settings.groq_api_key,
                    model="llama3-70b-8192"  # Stable Groq model
                )
            )
            logger.info(f"Groq provider loaded: {Provider.GROQ}")
        else:
            logger.warning("Groq API key not found, skipping Groq provider")

        # Ollama (always try to load, will check availability later)
        self.providers[Provider.OLLAMA] = OllamaProvider(
            ProviderConfig(
                base_url=settings.ollama_base_url,
                model="llama2"  # Default model
            )
        )

        logger.info(f"Loaded providers: {list(self.providers.keys())}")

    def get_available_providers(self) -> List[str]:
        """Get list of available providers"""
        return [name for name, provider in self.providers.items() if provider.is_available()]

    def get_provider(self, name: str) -> Optional[BaseProvider]:
        """Get a specific provider"""
        return self.providers.get(name)

    async def generate(self, prompt: str, provider: Optional[str] = None,
                      max_tokens: int = 1000, temperature: float = 0.7,
                      **kwargs) -> ProviderResponse:
        """Generate text using specified or best available provider"""
        # If specific provider requested
        if provider and provider in self.providers:
            selected_provider = self.providers[provider]
            if selected_provider.is_available():
                return await selected_provider.generate_with_timing(
                    prompt, max_tokens, temperature, **kwargs
                )

        # Auto-select best available provider
        available_providers = [(name, p) for name, p in self.providers.items() if p.is_available()]

        if not available_providers:
            raise ValueError("No LLM providers available")

        # Priority order: OpenAI -> Anthropic -> Google -> Ollama
        priority_order = [Provider.OPENAI, Provider.ANTHROPIC, Provider.GOOGLE, Provider.OLLAMA]
        for provider_name in priority_order:
            for name, p in available_providers:
                if name == provider_name:
                    logger.info(f"Using provider: {name}")
                    return await p.generate_with_timing(prompt, max_tokens, temperature, **kwargs)

        # Fallback to first available
        name, selected_provider = available_providers[0]
        logger.info(f"Using fallback provider: {name}")
        return await selected_provider.generate_with_timing(prompt, max_tokens, temperature, **kwargs)


# Global instance
provider_manager = ProviderManager()
