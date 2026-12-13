from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["app"] == "Lumen AI"

def test_tools_have_explicit_status():
    response = client.get("/api/tools")
    assert response.status_code == 200
    statuses = {item["status"] for item in response.json()["tools"]}
    assert "ready" in statuses
    assert "planned" in statuses

def test_provider_catalog_does_not_expose_secrets():
    response = client.get("/api/providers")
    assert response.status_code == 200
    provider = response.json()["providers"][0]
    assert "api_key" not in provider

def test_unknown_provider_is_rejected():
    response = client.post("/api/chat", json={"message":"hello","provider_id":"not-configured"})
    assert response.status_code == 404

def test_homepage_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "LUMEN" in response.text
