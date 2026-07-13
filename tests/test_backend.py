# Removed pytest import
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "app")))
from main import app

client = TestClient(app)

def test_api_status_requires_auth():
    # Calling endpoints without auth should return 401 Unauthorized
    response = client.get("/api/status")
    assert response.status_code == 401

def test_login_endpoint():
    # Login with default seeded admin credentials
    response = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "admin123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"
