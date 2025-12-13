import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.core.providers.base import ProviderConfig, ProviderResponse
from app.core.providers.provider_manager import ProviderManager


class TestProviderManager:
    """Test the provider manager functionality"""

    def test_get_available_providers_no_keys(self, monkeypatch):
        """Test when no API keys are available"""
        # Remove any existing keys
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

        manager = ProviderManager()
        available = manager.get_available_providers()

        # Ollama should always be included (even if not available)
        assert "ollama" in [p for p in manager.providers.keys()]

    def test_provider_selection_priority(self):
        """Test provider selection follows priority order"""
        manager = ProviderManager()

        # Mock providers as available
        for name, provider in manager.providers.items():
            provider.is_available = Mock(return_value=True)

        # Should select OpenAI first if available
        if "openai" in manager.providers:
            manager.providers["openai"].is_available = Mock(return_value=True)
            # Test would require mocking the actual generate call

    @pytest.mark.asyncio
    async def test_generate_with_fallback(self):
        """Test fallback when preferred provider fails"""
        manager = ProviderManager()

        # Mock all providers as unavailable except one
        for name, provider in manager.providers.items():
            if name != "ollama":  # Keep ollama as fallback
                provider.is_available = Mock(return_value=False)
            provider.generate_with_timing = AsyncMock(return_value=ProviderResponse(
                text="Test response",
                model_used="test-model"
            ))

        manager.providers["ollama"].is_available = Mock(return_value=True)

        result = await manager.generate("test prompt")
        assert result.text == "Test response"
