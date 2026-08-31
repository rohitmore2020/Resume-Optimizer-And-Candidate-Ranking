import pytest
from fastapi.testclient import TestClient
import sys
import os

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.core_api.main import app

client = TestClient(app)

def test_root_endpoint():
    """Verify that root endpoint returns operational meta info."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "operational"
    assert data["author"] == "Rohit More"

def test_health_check_endpoint():
    """Verify that /health endpoint returns healthy status and latency header."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "X-Process-Time-Sec" in response.headers
