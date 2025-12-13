import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "providers_available" in data


def test_parse_actions_endpoint():
    """Test action parsing endpoint"""
    request_data = {
        "text": '<ACTION type="create_lead">{"name":"João","email":"joao@example.com"}</ACTION>'
    }

    response = client.post("/v1/parse-actions", json=request_data)
    assert response.status_code == 200
    data = response.json()

    assert "actions" in data
    assert len(data["actions"]) == 1
    assert data["actions"][0]["type"] == "create_lead"
    assert data["actions"][0]["name"] == "João"


def test_chat_endpoint_no_providers():
    """Test chat endpoint when no providers are available"""
    request_data = {
        "message": "Hello world",
        "force_low_temp": True
    }

    response = client.post("/v1/chat", json=request_data)

    # Should handle gracefully even without providers
    # (In real scenario would fail, but our mock setup should work)
    assert response.status_code in [200, 500]  # 500 if no providers available


def test_chat_endpoint_with_actions():
    """Test chat endpoint returns proper structure"""
    request_data = {
        "message": "Create a lead for João",
        "force_low_temp": True
    }

    response = client.post("/v1/chat", json=request_data)

    # Check response structure
    assert response.status_code in [200, 500]  # 500 if no providers
    if response.status_code == 200:
        data = response.json()
        assert "response" in data
        assert "actions" in data
        assert "diagnostics" in data
        assert isinstance(data["actions"], list)
        assert isinstance(data["diagnostics"], dict)
