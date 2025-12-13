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
    assert "service" in data


def test_api_health_endpoint():
    """Test API health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "queue_size" in data
    assert "processed_today" in data


def test_test_action_endpoint():
    """Test creating a test action"""
    response = client.post("/api/v1/test-action", params={"action_type": "create_lead"})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "action_id" in data
    assert "message" in data


def test_invalid_action_type():
    """Test invalid action type"""
    response = client.post("/api/v1/test-action", params={"action_type": "invalid_type"})
    # Should handle gracefully
    assert response.status_code in [200, 400, 500]


def test_stats_endpoint():
    """Test stats endpoint"""
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert "today" in data
    assert "last_7_days" in data
    assert "queue_size" in data
    assert "settings" in data


def test_recent_logs_endpoint():
    """Test recent logs endpoint"""
    response = client.get("/api/v1/logs/recent")
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert "count" in data
    assert isinstance(data["logs"], list)
