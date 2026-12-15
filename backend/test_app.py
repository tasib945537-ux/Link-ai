from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["app"] == "Lumen AI"
    assert "ai_ready" in response.json()
    assert "provider_count" in response.json()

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
    assert "Lumen AI" in response.text
    assert "What can I help with?" in response.text
    assert "Apps & connections" in response.text

def test_integrations_catalog_is_available_without_secrets():
    response = client.get("/api/integrations")
    assert response.status_code == 200
    payload = response.json()
    ids = {item["id"] for item in payload["integrations"]}
    assert {"github", "google-drive", "dropbox", "notion", "gmail", "figma", "canva", "activepieces", "n8n", "browser-use", "whisper", "piper-tts", "mcp-python-sdk", "comfyui", "invokeai", "mcp"} <= ids
    assert payload["security"]["secrets_exposed"] is False
    assert payload["security"]["remote_tool_execution"] is False


def test_mcp_registry_only_returns_safe_metadata(monkeypatch):
    import backend.integrations as integrations
    monkeypatch.setenv("MCP_SERVERS_JSON", '[{"id":"demo","name":"Demo server","url":"https://mcp.example.com/mcp","transport":"streamable-http","headers":{"Authorization":"secret"}}]')
    result = integrations.list_integrations()
    assert result["mcp_servers"] == [{"id":"demo","name":"Demo server","endpoint_host":"mcp.example.com","status":"configured","transport":"streamable-http"}]


def test_mcp_registry_rejects_non_https_and_loopback(monkeypatch):
    import backend.integrations as integrations
    monkeypatch.setenv("MCP_SERVERS_JSON", '[{"id":"bad","name":"Bad","url":"http://example.com/mcp"}]')
    import pytest
    with pytest.raises(RuntimeError):
        integrations.list_integrations()
    monkeypatch.setenv("MCP_SERVERS_JSON", '[{"id":"bad","name":"Bad","url":"https://127.0.0.1/mcp"}]')
    with pytest.raises(RuntimeError):
        integrations.list_integrations()


def test_unavailable_hosted_provider_returns_clear_error(monkeypatch):
    import backend.app as module
    original = module.PROVIDERS[0].get("available", True)
    monkeypatch.setitem(module.PROVIDERS[0], "available", False)
    response = client.post("/api/chat", json={"message":"hello","provider_id":module.PROVIDERS[0]["id"]})
    assert response.status_code == 503
    assert "No AI model is connected" in response.json()["detail"]
    monkeypatch.setitem(module.PROVIDERS[0], "available", original)


def test_conversation_crud_and_message_history():
    created = client.post("/api/conversations", json={"title":"Context test"})
    assert created.status_code == 200
    conversation_id = created.json()["id"]
    first = client.post(f"/api/conversations/{conversation_id}/messages", json={"role":"user","content":"Remember my project is Lumen AI."})
    second = client.post(f"/api/conversations/{conversation_id}/messages", json={"role":"assistant","content":"I will use that context in this chat."})
    assert first.status_code == 200 and second.status_code == 200
    loaded = client.get(f"/api/conversations/{conversation_id}")
    assert loaded.status_code == 200
    assert [m["role"] for m in loaded.json()["messages"]] == ["user","assistant"]
    assert loaded.json()["messages"][0]["content"] == "Remember my project is Lumen AI."
