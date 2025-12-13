"""
Anthropic provider implementation
"""
import os
from typing import Optional
import anthropic
from .base import BaseProvider, ProviderConfig, ProviderResponse


class AnthropicProvider(BaseProvider):
    """Anthropic Claude provider"""

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.client = anthropic.AsyncAnthropic(
            api_key=config.api_key or os.getenv("ANTHROPIC_API_KEY")
        )

    async def generate(self, prompt: str, max_tokens: int = 1000,
                      temperature: float = 0.7, **kwargs) -> ProviderResponse:
        """Generate text using Anthropic"""
        try:
            response = await self.client.messages.create(
                model=self.config.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system="You are a helpful assistant.",
                messages=[{"role": "user", "content": prompt}],
                **kwargs
            )

            return ProviderResponse(
                text=response.content[0].text,
                model_used=response.model,
                usage={
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            )
        except Exception as e:
            self.logger.error(f"Anthropic API error: {e}")
            raise

    def is_available(self) -> bool:
        """Check if Anthropic is available"""
        return bool(self.config.api_key or os.getenv("ANTHROPIC_API_KEY"))
