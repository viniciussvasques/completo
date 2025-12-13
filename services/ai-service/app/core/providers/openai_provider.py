"""
OpenAI provider implementation
"""
import os
from typing import Optional
import openai
from .base import BaseProvider, ProviderConfig, ProviderResponse


class OpenAIProvider(BaseProvider):
    """OpenAI GPT provider"""

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.client = openai.AsyncOpenAI(
            api_key=config.api_key or os.getenv("OPENAI_API_KEY"),
            base_url=config.base_url
        )

    async def generate(self, prompt: str, max_tokens: int = 1000,
                      temperature: float = 0.7, **kwargs) -> ProviderResponse:
        """Generate text using OpenAI"""
        try:
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )

            return ProviderResponse(
                text=response.choices[0].message.content,
                model_used=response.model,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            )
        except Exception as e:
            self.logger.error(f"OpenAI API error: {e}")
            raise

    def is_available(self) -> bool:
        """Check if OpenAI is available"""
        return bool(self.config.api_key or os.getenv("OPENAI_API_KEY"))
