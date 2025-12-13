import os
from app.core.config import Settings, settings


def test_settings_from_env():
    """Test loading settings from environment variables"""
    # Test default values
    test_settings = Settings()
    assert test_settings.qdrant_url == "http://localhost:6333"
    assert test_settings.default_temperature == 0.7
    assert test_settings.deterministic_temperature == 0.0


def test_global_settings_instance():
    """Test that global settings instance is properly initialized"""
    # Should not raise exceptions
    assert hasattr(settings, 'qdrant_url')
    assert hasattr(settings, 'default_temperature')
    assert hasattr(settings, 'enable_rag')


def test_deterministic_temperature():
    """Test that deterministic temperature is properly configured"""
    assert settings.deterministic_temperature == 0.0
    assert settings.default_temperature == 0.7

    # Deterministic should be lower than default for action stability
    assert settings.deterministic_temperature < settings.default_temperature
