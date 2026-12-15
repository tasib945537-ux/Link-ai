from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["app"] == "Lumen AI"
    assert response.json()["version"] == app.version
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
    assert payload["security"]["oauth_runtime_enabled"] is False
    assert payload["security"]["user_authentication_enabled"] is False
    assert payload["security"]["per_user_isolation_enabled"] is False
    assert payload["security"]["writes_require_confirmation"] is True
    assert len(payload["security"]["activation_blockers"]) >= 3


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
    from backend import storage
    storage.init_db()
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


def test_chat_message_builder_uses_recent_conversation_context():
    from backend.app import ChatRequest, build_chat_messages
    from backend import storage
    conversation_id = storage.create_conversation("Chat context test")
    storage.add_message(conversation_id, "user", "My project is called Lumen AI.")
    storage.add_message(conversation_id, "assistant", "Understood.")
    storage.add_message(conversation_id, "user", "What is my project called?")
    messages = build_chat_messages(ChatRequest(
        message="What is my project called?",
        provider_id="local",
        conversation_id=conversation_id
    ))
    assert messages[-3]["content"] == "My project is called Lumen AI."
    assert messages[-2]["content"] == "Understood."
    assert messages[-1]["content"] == "What is my project called?"


def test_chat_message_builder_rejects_unknown_conversation():
    import pytest
    from fastapi import HTTPException
    from backend.app import ChatRequest, build_chat_messages
    with pytest.raises(HTTPException) as error:
        build_chat_messages(ChatRequest(
            message="hello",
            provider_id="local",
            conversation_id=999999999
        ))
    assert error.value.status_code == 404


def test_hosted_default_uses_keyless_kilo_gateway(monkeypatch):
    import backend.app as module
    monkeypatch.setattr(module, "HOSTED_RUNTIME", True)
    monkeypatch.setattr(module, "DEFAULT_BASE", "https://ai-gateway.kilo.ai/api/v1")
    monkeypatch.setattr(module, "DEFAULT_MODEL", "google/gemma-4-26b-a4b-it:free")
    monkeypatch.setattr(module, "DEFAULT_KEY", "")
    monkeypatch.delenv("PROVIDERS_JSON", raising=False)
    providers = module.load_providers()
    assert providers[0]["id"] == "kilo-free"
    assert providers[0]["base_url"] == "https://ai-gateway.kilo.ai/api/v1"
    assert providers[0]["api_key"] == ""
    assert providers[0]["dynamic_free_catalog"] is True


def test_dynamic_provider_catalog_only_accepts_free_models(monkeypatch):
    import asyncio
    import backend.app as module

    class FakeResponse:
        def raise_for_status(self): pass
        def json(self):
            return {"data": [
                {"id": "google/gemma-free:free"},
                {"id": "openai/paid-model", "pricing": {"prompt": "0.00001", "completion": "0.00002"}},
                {"id": "meta/free-model:free", "pricing": {"prompt": "0", "completion": "0"}}
            ]}

    class FakeClient:
        def __init__(self, *args, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def get(self, url): return FakeResponse()

    monkeypatch.setattr(module.httpx, "AsyncClient", FakeClient)
    provider = {"dynamic_free_catalog": True, "available": False, "models": []}
    monkeypatch.setattr(module, "PROVIDERS", [provider])
    asyncio.run(module.refresh_provider_catalog())
    assert provider["available"] is True
    assert set(provider["models"]) == {"google/gemma-free:free", "meta/free-model:free"}
    assert "openai/paid-model" not in provider["models"]


def test_image_tools_are_listed_as_ready():
    response = client.get("/api/tools")
    items = {item["id"]: item for item in response.json()["tools"]}
    assert items["image-tools"]["status"] == "ready"
    assert "generation" in items["image-studio"]["description"].lower()


def test_image_conversion_webp():
    from io import BytesIO
    from PIL import Image
    source = BytesIO()
    Image.new("RGB", (12, 8), (120, 40, 200)).save(source, format="PNG")
    response = client.post(
        "/api/media/image/convert?output_format=webp",
        files={"file": ("sample.png", source.getvalue(), "image/png")}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/webp"
    assert response.content[:4] == b"RIFF"


def test_image_conversion_rejects_unsupported_format():
    from io import BytesIO
    response = client.post(
        "/api/media/image/convert?output_format=svg",
        files={"file": ("sample.png", BytesIO(b"not-an-image").getvalue(), "image/png")}
    )
    assert response.status_code == 422



def test_backup_requires_server_token(monkeypatch):
    monkeypatch.delenv("LUMEN_BACKUP_TOKEN", raising=False)
    response = client.get("/api/backup/export")
    assert response.status_code == 503


def test_backup_export_restore_round_trip(monkeypatch):
    from backend import storage
    monkeypatch.setenv("LUMEN_BACKUP_TOKEN", "test-backup-token")
    storage.init_db()
    created = client.post("/api/conversations", json={"title": "Backup round trip"})
    conversation_id = created.json()["id"]
    client.post(
        f"/api/conversations/{conversation_id}/messages",
        json={"role": "user", "content": "backup test message"},
    )
    exported = client.get("/api/backup/export", headers={"Authorization": "Bearer test-backup-token"})
    assert exported.status_code == 200
    snapshot = exported.json()
    assert snapshot["format"] == "lumen-ai-backup"
    assert any(c["title"] == "Backup round trip" for c in snapshot["conversations"])
    restored = client.post(
        "/api/backup/restore",
        headers={"Authorization": "Bearer test-backup-token"},
        json={"snapshot": snapshot},
    )
    assert restored.status_code == 200
    assert restored.json()["restored_conversations"] == len(snapshot["conversations"])
    assert any(c["title"] == "Backup round trip" for c in client.get("/api/conversations").json()["conversations"])


def test_backup_rejects_bad_token_and_invalid_snapshot(monkeypatch):
    monkeypatch.setenv("LUMEN_BACKUP_TOKEN", "correct-token")
    denied = client.get("/api/backup/export", headers={"Authorization": "Bearer wrong-token"})
    assert denied.status_code == 401
    invalid = client.post(
        "/api/backup/restore",
        headers={"Authorization": "Bearer correct-token"},
        json={"snapshot": {"format": "not-lumen", "version": 99, "conversations": [], "messages": []}},
    )
    assert invalid.status_code == 422



def test_media_status_reports_unconfigured_providers(monkeypatch):
    for name in ("IMAGE_BASE_URL","IMAGE_API_KEY","IMAGE_MODEL","AUDIO_BASE_URL","AUDIO_API_KEY","STT_MODEL","TTS_MODEL"):
        monkeypatch.delenv(name, raising=False)
    response = client.get("/api/media/status")
    assert response.status_code == 200
    capabilities = response.json()["capabilities"]
    assert capabilities == {
        "image_generation": False,
        "speech_to_text": False,
        "text_to_speech": False,
        "video_generation": False,
    }


def test_media_generation_endpoints_fail_closed_without_provider(monkeypatch):
    for name in ("IMAGE_BASE_URL","IMAGE_API_KEY","IMAGE_MODEL","AUDIO_BASE_URL","AUDIO_API_KEY","STT_MODEL","TTS_MODEL"):
        monkeypatch.delenv(name, raising=False)
    image = client.post("/api/media/image/generate", json={"prompt":"A simple blue circle"})
    speech = client.post("/api/media/audio/speech", json={"text":"Hello"})
    transcript = client.post(
        "/api/media/audio/transcribe",
        files={"file": ("voice.wav", b"RIFF0000WAVE", "audio/wav")},
    )
    assert image.status_code == 503
    assert speech.status_code == 503
    assert transcript.status_code == 503


def test_media_request_validation():
    bad_size = client.post(
        "/api/media/image/generate",
        json={"prompt":"Test image", "size":"1x1"},
    )
    empty_text = client.post("/api/media/audio/speech", json={"text":""})
    assert bad_size.status_code == 422
    assert empty_text.status_code == 422


def test_media_tools_are_described_as_configurable():
    response = client.get("/api/tools")
    items = {item["id"]: item for item in response.json()["tools"]}
    assert items["image-studio"]["status"] == "configurable"
    assert items["audio-studio"]["status"] == "configurable"
    assert items["video-studio"]["status"] == "planned"



def test_web_status_reports_search_and_browser_configuration(monkeypatch):
    monkeypatch.delenv("SEARXNG_URL", raising=False)
    monkeypatch.delenv("FIRECRAWL_BASE_URL", raising=False)
    monkeypatch.delenv("FIRECRAWL_API_KEY", raising=False)
    response=client.get("/api/web/status")
    assert response.status_code==200
    assert response.json()["search_ready"] is False
    assert response.json()["browser_read_ready"] is False
    assert response.json()["automation_enabled"] is False


def test_search_endpoint_validates_query():
    empty=client.post("/api/search",json={"query":" "})
    long=client.post("/api/search",json={"query":"x"*401})
    assert empty.status_code==422
    assert long.status_code==422


def test_browser_read_fails_closed_without_provider(monkeypatch):
    monkeypatch.delenv("FIRECRAWL_BASE_URL",raising=False)
    monkeypatch.delenv("FIRECRAWL_API_KEY",raising=False)
    response=client.post("/api/browser/read",json={"url":"https://example.com"})
    assert response.status_code==503


def test_browser_read_rejects_unsafe_urls(monkeypatch):
    monkeypatch.setenv("FIRECRAWL_BASE_URL","https://api.example.com")
    monkeypatch.setenv("FIRECRAWL_API_KEY","test")
    for url in ("http://example.com","https://127.0.0.1","https://localhost","https://example.com:8443"):
        response=client.post("/api/browser/read",json={"url":url})
        assert response.status_code==422


def test_prompt_assist_generates_prompt_with_selected_model(monkeypatch):
    import backend.app as module
    class FakeResponse:
        def raise_for_status(self): pass
        def json(self): return {"choices":[{"message":{"content":"Build a safe sample app. Include tests."}}]}
    class FakeClient:
        def __init__(self,*args,**kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self,*args): pass
        async def post(self,*args,**kwargs): return FakeResponse()
    monkeypatch.setattr(module.httpx,"AsyncClient",FakeClient)
    monkeypatch.setattr(module,"PROVIDERS",[{"id":"test","name":"Test","base_url":"https://example.test/v1","model":"test-model","api_key":"","available":True}])
    response=client.post("/api/prompt/assist",json={"task":"make an app","style":"code","provider_id":"test"})
    assert response.status_code==200
    assert response.json()["prompt"]=="Build a safe sample app. Include tests."
    assert response.json()["model"]=="test-model"


def test_prompt_assist_rejects_unknown_style():
    response=client.post("/api/prompt/assist",json={"task":"make an app","style":"unknown"})
    assert response.status_code==422
