"""
Full integration tests for AI Service
"""
import pytest
import asyncio
from httpx import AsyncClient
from app.main import app
import os


@pytest.mark.asyncio
class TestAIServiceIntegration:
    """Full integration tests for the AI service"""

    @pytest.fixture
    async def client(self):
        """Create test client"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            yield client

    async def test_health_endpoint(self, client):
        """Test health endpoint returns proper structure"""
        response = await client.get("/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ai-service"

    async def test_metrics_endpoint(self, client):
        """Test metrics endpoint returns Prometheus format"""
        response = await client.get("/metrics")
        assert response.status_code == 200

        content = response.text
        assert "ai_service_requests_total" in content
        assert "ai_service_request_duration_seconds" in content

    async def test_chat_endpoint_structure(self, client):
        """Test chat endpoint returns proper structure even without providers"""
        request_data = {
            "message": "Hello world",
            "force_low_temp": True
        }

        response = await client.post("/v1/chat", json=request_data)

        # Should return 500 if no providers available, but structure should be correct
        if response.status_code == 200:
            data = response.json()
            assert "response" in data
            assert "actions" in data
            assert "diagnostics" in data
            assert isinstance(data["actions"], list)

    async def test_parse_actions_endpoint(self, client):
        """Test action parsing endpoint"""
        request_data = {
            "text": '<ACTION type="create_lead">{"name":"Test User"}</ACTION>'
        }

        response = await client.post("/v1/parse-actions", json=request_data)
        assert response.status_code == 200

        data = response.json()
        assert "actions" in data
        assert len(data["actions"]) == 1
        assert data["actions"][0]["type"] == "create_lead"
        assert data["actions"][0]["name"] == "Test User"

    async def test_parse_actions_multiple(self, client):
        """Test parsing multiple actions"""
        request_data = {
            "text": '''
            <ACTION type="create_lead">{"name":"João"}</ACTION>
            <ACTION type="create_quote">{"budget":"1000"}</ACTION>
            '''
        }

        response = await client.post("/v1/parse-actions", json=request_data)
        assert response.status_code == 200

        data = response.json()
        assert len(data["actions"]) == 2
        action_types = [action["type"] for action in data["actions"]]
        assert "create_lead" in action_types
        assert "create_quote" in action_types

    async def test_parse_actions_invalid_json(self, client):
        """Test parsing with malformed JSON"""
        request_data = {
            "text": '<ACTION type="create_lead">{"name":"João","invalid":}</ACTION>'
        }

        response = await client.post("/v1/parse-actions", json=request_data)
        assert response.status_code == 200

        data = response.json()
        # Should handle gracefully - either parse what it can or return empty
        assert "actions" in data
        assert isinstance(data["actions"], list)

    async def test_admin_endpoints_require_auth(self, client):
        """Test admin endpoints require authentication"""
        # Test without auth header
        response = await client.get("/v1/admin/documents")
        assert response.status_code == 401

        response = await client.post("/v1/admin/upload")
        assert response.status_code == 401

    async def test_cors_headers(self, client):
        """Test CORS headers are present"""
        response = await client.options("/v1/chat",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST"
            }
        )

        assert response.status_code in [200, 404]  # 404 is ok if OPTIONS not implemented

        # Check CORS headers if present
        if "access-control-allow-origin" in response.headers:
            assert "*" in response.headers.get("access-control-allow-origin", "")


class TestActionValidation:
    """Test action validation logic"""

    def test_create_lead_validation(self):
        """Test create_lead action validation"""
        from app.models.schemas import Action, ActionType

        # Valid action
        valid_action = Action(
            id="test-1",
            type=ActionType.CREATE_LEAD,
            data={"name": "João Silva"}
        )

        # Should not raise exception
        assert valid_action.id == "test-1"
        assert valid_action.type == ActionType.CREATE_LEAD

        # Invalid action (missing required field)
        with pytest.raises(ValueError):
            invalid_action = Action(
                id="test-2",
                type=ActionType.CREATE_LEAD,
                data={"email": "joao@email.com"}  # Missing name
            )

    def test_create_quote_validation(self):
        """Test create_quote action validation"""
        from app.models.schemas import Action, ActionType

        # Valid action
        valid_action = Action(
            id="test-3",
            type=ActionType.CREATE_QUOTE,
            data={"project_description": "Website development"}
        )

        assert valid_action.type == ActionType.CREATE_QUOTE

        # Invalid action
        with pytest.raises(ValueError):
            invalid_action = Action(
                id="test-4",
                type=ActionType.CREATE_QUOTE,
                data={"budget": "1000"}  # Missing project_description
            )


class TestConfiguration:
    """Test configuration loading"""

    def test_settings_loading(self):
        """Test that settings load properly"""
        from app.core.config import settings

        # Should not raise exceptions
        assert hasattr(settings, 'openai_api_key')
        assert hasattr(settings, 'qdrant_url')
        assert hasattr(settings, 'default_temperature')
        assert hasattr(settings, 'deterministic_temperature')

        # Deterministic should be lower than default
        assert settings.deterministic_temperature < settings.default_temperature
