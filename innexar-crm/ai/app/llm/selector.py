"""
LLM Provider Selector
Manages multiple LLM providers and selects the best one based on availability and priority
"""

import asyncio
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import litellm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.core.database import get_db
from app.core.models import ModelConfig
from app.core.config import settings

@dataclass
class LLMResponse:
    """Standardized LLM response"""
    content: str
    model_used: str
    provider: str
    tokens_used: int = 0
    finish_reason: str = "stop"
    metadata: Dict[str, Any] = None

class LLMSelector:
    """Manages LLM provider selection and execution"""

    def __init__(self):
        self.providers = {}
        self._initialized = False
        self._last_config_check = 0
        self._config_cache_ttl = 300  # 5 minutes

    async def initialize(self):
        """Initialize LLM providers"""
        await self._load_provider_configs()
        self._initialized = True

    async def _load_provider_configs(self):
        """Load model configurations from database"""
        async with get_db() as db:
            result = await db.execute(
                select(ModelConfig).where(ModelConfig.is_active == True)
                .order_by(ModelConfig.priority.desc())
            )
            configs = result.scalars().all()

            self.providers = {}
            for config in configs:
                provider_key = f"{config.provider}/{config.model_name}"
                self.providers[provider_key] = {
                    "config": config,
                    "last_used": 0,
                    "error_count": 0,
                    "consecutive_errors": 0
                }

    async def _ensure_configs_fresh(self):
        """Ensure provider configs are up to date"""
        current_time = time.time()
        if current_time - self._last_config_check > self._config_cache_ttl:
            await self._load_provider_configs()
            self._last_config_check = current_time

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        model_preference: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        """
        Generate response using the best available LLM provider

        Args:
            messages: List of message dicts with 'role' and 'content'
            model_preference: Preferred model (optional)
            temperature: Temperature override
            max_tokens: Max tokens override
            **kwargs: Additional parameters

        Returns:
            LLMResponse: Standardized response object
        """
        if not self._initialized:
            await self.initialize()

        await self._ensure_configs_fresh()

        # Select best provider
        provider_config = self._select_best_provider(model_preference)

        if not provider_config:
            raise Exception("No active LLM providers available")

        config = provider_config["config"]

        # Prepare parameters
        call_params = {
            "model": f"{config.provider}/{config.model_name}",
            "messages": messages,
            "temperature": temperature or config.temperature,
            "max_tokens": max_tokens or config.max_tokens,
            "api_key": config.api_key,
            **kwargs
        }

        # Set API base if configured
        if config.base_url:
            call_params["api_base"] = config.base_url

        # Set provider-specific API keys
        if config.provider == "openai" and config.api_key:
            import openai
            openai.api_key = config.api_key
        elif config.provider == "gemini" and config.api_key:
            import google.generativeai as genai
            genai.configure(api_key=config.api_key)

        try:
            # Make the API call
            start_time = time.time()
            response = await litellm.acompletion(**call_params)
            response_time = time.time() - start_time

            # Extract response data
            choice = response.choices[0]
            content = choice.message.content
            finish_reason = choice.finish_reason

            # Get token usage
            tokens_used = getattr(response, 'usage', {}).get('total_tokens', 0)

            # Update provider stats
            await self._update_provider_stats(config.id, True, tokens_used, response_time)

            return LLMResponse(
                content=content,
                model_used=config.model_name,
                provider=config.provider,
                tokens_used=tokens_used,
                finish_reason=finish_reason,
                metadata={
                    "response_time": response_time,
                    "model_config_id": config.id
                }
            )

        except Exception as e:
            # Update error stats
            await self._update_provider_stats(config.id, False, 0, 0, str(e))

            # Try fallback provider if available
            fallback_response = await self._try_fallback_provider(
                messages, model_preference, temperature, max_tokens, config.provider, **kwargs
            )

            if fallback_response:
                return fallback_response

            raise Exception(f"LLM call failed for {config.provider}/{config.model_name}: {str(e)}")

    def _select_best_provider(self, model_preference: Optional[str] = None) -> Optional[Dict]:
        """Select the best available provider based on priority and health"""

        if model_preference:
            # Look for specific model preference
            for provider_key, provider_data in self.providers.items():
                if model_preference in provider_key and provider_data["consecutive_errors"] < 3:
                    return provider_data

        # Select by priority (highest first) and health
        available_providers = [
            (key, data) for key, data in self.providers.items()
            if data["consecutive_errors"] < 3  # Max 3 consecutive errors
        ]

        if not available_providers:
            return None

        # Sort by priority (descending)
        available_providers.sort(key=lambda x: x[1]["config"].priority, reverse=True)

        return available_providers[0][1]

    async def _try_fallback_provider(
        self,
        messages: List[Dict[str, str]],
        model_preference: Optional[str],
        temperature: Optional[float],
        max_tokens: Optional[int],
        failed_provider: str,
        **kwargs
    ) -> Optional[LLMResponse]:
        """Try to use a fallback provider"""

        # Find providers from different providers than the failed one
        fallback_providers = [
            (key, data) for key, data in self.providers.items()
            if not key.startswith(failed_provider + "/") and data["consecutive_errors"] < 3
        ]

        if not fallback_providers:
            return None

        # Sort by priority and try the best one
        fallback_providers.sort(key=lambda x: x[1]["config"].priority, reverse=True)

        try:
            return await self.generate_response(
                messages, fallback_providers[0][0], temperature, max_tokens, **kwargs
            )
        except Exception:
            return None

    async def _update_provider_stats(
        self,
        config_id: int,
        success: bool,
        tokens_used: int,
        response_time: float,
        error_message: Optional[str] = None
    ):
        """Update provider statistics"""
        try:
            async with get_db() as db:
                if success:
                    # Update success stats
                    await db.execute(
                        update(ModelConfig).where(ModelConfig.id == config_id).values(
                            total_requests=ModelConfig.total_requests + 1,
                            total_tokens=ModelConfig.total_tokens + tokens_used,
                            last_used_at=time.time()  # This should be datetime, but for now...
                        )
                    )
                    # Reset error count on success
                    if config_id in self.providers:
                        self.providers[config_id]["consecutive_errors"] = 0

                else:
                    # Update error stats
                    if config_id in self.providers:
                        self.providers[config_id]["consecutive_errors"] += 1
                        self.providers[config_id]["error_count"] += 1

                    # Could log error to database here if needed

        except Exception as e:
            print(f"Failed to update provider stats: {e}")

    async def get_available_models(self) -> List[Dict]:
        """Get list of available models"""
        if not self._initialized:
            await self.initialize()

        await self._ensure_configs_fresh()

        models = []
        for provider_key, provider_data in self.providers.items():
            config = provider_data["config"]
            models.append({
                "id": config.id,
                "provider": config.provider,
                "model_name": config.model_name,
                "display_name": config.display_name,
                "is_active": config.is_active,
                "priority": config.priority,
                "capabilities": config.capabilities,
                "context_window": config.context_window
            })

        return models

    async def get_provider_health(self) -> Dict:
        """Get health status of all providers"""
        health = {}

        for provider_key, provider_data in self.providers.items():
            config = provider_data["config"]
            health[provider_key] = {
                "active": config.is_active,
                "priority": config.priority,
                "error_count": provider_data["error_count"],
                "consecutive_errors": provider_data["consecutive_errors"],
                "total_requests": config.total_requests,
                "total_tokens": config.total_tokens,
                "last_used": config.last_used_at
            }

        return health
