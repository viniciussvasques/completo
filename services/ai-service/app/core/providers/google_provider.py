"""
Google provider implementation
"""
import os
from typing import Optional
import google.generativeai as genai
from .base import BaseProvider, ProviderConfig, ProviderResponse


class GoogleProvider(BaseProvider):
    """Google Gemini provider"""

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        api_key = config.api_key or os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(self.config.model)

    async def generate(self, prompt: str, max_tokens: int = 1000,
                      temperature: float = 0.7, **kwargs) -> ProviderResponse:
        """Generate text using Google Gemini"""
        try:
            # Gemini has different parameter names
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            )

            response = await self.model.generate_content_async(
                prompt,
                generation_config=generation_config,
                **kwargs
            )

            return ProviderResponse(
                text=response.text,
                model_used=self.config.model,
                usage={
                    "prompt_token_count": response.usage_metadata.prompt_token_count,
                    "candidates_token_count": response.usage_metadata.candidates_token_count,
                    "total_token_count": response.usage_metadata.total_token_count
                }
            )
        except Exception as e:
            self.logger.error(f"Google API error: {e}")
            raise

    def is_available(self) -> bool:
        """Check if Google is available"""
        return bool(self.config.api_key or os.getenv("GOOGLE_API_KEY"))
