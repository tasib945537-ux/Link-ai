"""Safe integration catalog and MCP server registry foundation.

Secrets are read from environment variables and never returned by API responses.
This module deliberately does not execute arbitrary remote tools. MCP transport,
OAuth consent/callback handling, and per-user credential storage are separate
follow-up milestones that require authenticated deployment.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any
from urllib.parse import urlparse

CATALOG: list[dict[str, Any]] = [
    {"id":"github","name":"GitHub","category":"Developer","description":"Repositories, issues, pull requests, code review and Actions.","capabilities":["repositories.read","issues.read","pull_requests.read","actions.read"],"auth":"oauth_or_github_app","status":"planned"},
    {"id":"google-drive","name":"Google Drive","category":"Files","description":"Find, read and export user-selected Drive files.","capabilities":["files.search","files.read","files.export"],"auth":"oauth","status":"planned"},
    {"id":"dropbox","name":"Dropbox","category":"Files","description":"Search, read and save files in selected Dropbox folders.","capabilities":["files.search","files.read","files.write"],"auth":"oauth","status":"planned"},
    {"id":"notion","name":"Notion","category":"Workspace","description":"Search workspace pages and create user-approved notes.","capabilities":["pages.search","pages.read","pages.create"],"auth":"oauth","status":"planned"},
    {"id":"gmail","name":"Gmail","category":"Communication","description":"Search and read mail; draft replies. Sending requires confirmation.","capabilities":["messages.search","messages.read","drafts.create"],"auth":"oauth","status":"planned"},
    {"id":"google-calendar","name":"Google Calendar","category":"Productivity","description":"Read events and availability; create events only after confirmation.","capabilities":["events.read","availability.read","events.create"],"auth":"oauth","status":"planned"},
    {"id":"figma","name":"Figma","category":"Design","description":"Inspect design context and create or export design drafts.","capabilities":["files.read","designs.create","assets.export"],"auth":"oauth","status":"planned"},
    {"id":"canva","name":"Canva","category":"Design","description":"Create and edit user-approved designs.","capabilities":["designs.create","designs.edit","exports.create"],"auth":"oauth","status":"planned"},
    {"id":"activepieces","name":"Activepieces","category":"Automation","description":"Connect app workflows and automation triggers.","capabilities":["flows.list","flows.run"],"auth":"self_hosted_or_oauth","status":"planned"},
    {"id":"comfyui","name":"ComfyUI","category":"Media","description":"Self-hosted image and supported media generation workflows.","capabilities":["images.generate","images.edit","workflows.run"],"auth":"self_hosted","status":"planned"},
    {"id":"invokeai","name":"InvokeAI","category":"Media","description":"Self-hosted image generation, canvas and inpainting.","capabilities":["images.generate","images.edit","images.inpaint"],"auth":"self_hosted","status":"planned"},
    {"id":"whisper","name":"Whisper-compatible STT","category":"Audio","description":"Speech-to-text through a configured local or remote service.","capabilities":["audio.transcribe"],"auth":"self_hosted_or_provider","status":"planned"},
    {"id":"tts","name":"Text to Speech","category":"Audio","description":"Generate speech through a configured TTS service.","capabilities":["audio.synthesize"],"auth":"self_hosted_or_provider","status":"planned"},
    {"id":"browser","name":"Browser automation","category":"Research","description":"Read public pages and run approved browser workflows.","capabilities":["web.read","web.search"],"auth":"self_hosted","status":"planned"},
    {"id":"n8n","name":"n8n","category":"Automation","description":"Self-hosted workflow automation with many app integrations; review its fair-code license before deployment.","capabilities":["workflows.list","workflows.trigger"],"auth":"self_hosted","status":"planned"},
    {"id":"browser-use","name":"Browser Use","category":"Research","description":"Browser automation adapter for approved public browsing tasks; isolate browser sessions.","capabilities":["browser.navigate","browser.extract"],"auth":"self_hosted","status":"planned"},
    {"id":"openai-whisper","name":"OpenAI Whisper","category":"Audio","description":"Open-source speech recognition for transcription; requires compute and model files.","capabilities":["audio.transcribe"],"auth":"self_hosted","status":"planned"},
    {"id":"piper-tts","name":"Piper TTS","category":"Audio","description":"Local neural text-to-speech; review GPL-3.0 and voice-model licenses.","capabilities":["audio.synthesize"],"auth":"self_hosted","status":"planned"},
    {"id":"mcp-python-sdk","name":"MCP Python SDK","category":"Developer","description":"Official Python SDK foundation for MCP clients and servers.","capabilities":["mcp.client","mcp.server"],"auth":"library","status":"planned"},
    {"id":"mcp","name":"MCP servers","category":"Extensibility","description":"Discover and call approved tools from explicitly allowlisted MCP servers.","capabilities":["mcp.tools.list","mcp.tools.call"],"auth":"per_server","status":"foundation"},
]

_SERVER_ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}$")


def _configured_mcp_servers() -> list[dict[str, Any]]:
    """Return safe public metadata only; never expose headers or credentials."""
    raw = os.getenv("MCP_SERVERS_JSON", "").strip()
    if not raw:
        return []
    try:
        entries = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("MCP_SERVERS_JSON must be valid JSON.") from exc
    if not isinstance(entries, list) or len(entries) > 30:
        raise RuntimeError("MCP_SERVERS_JSON must be an array of at most 30 servers.")
    result = []
    seen: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise RuntimeError("Each MCP server entry must be an object.")
        server_id = str(entry.get("id", "")).strip()
        name = str(entry.get("name", "")).strip()
        endpoint = str(entry.get("url", "")).strip()
        parsed = urlparse(endpoint)
        if not _SERVER_ID.fullmatch(server_id) or server_id in seen:
            raise RuntimeError("MCP server IDs must be unique and use letters, digits, dot, underscore or dash.")
        if not name or len(name) > 100:
            raise RuntimeError("Each MCP server needs a name of at most 100 characters.")
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise RuntimeError("MCP server endpoints must use HTTPS and must not contain embedded credentials.")
        if parsed.hostname in {"localhost", "127.0.0.1", "::1"}:
            raise RuntimeError("Loopback MCP endpoints are not accepted in hosted configuration.")
        seen.add(server_id)
        result.append({"id": server_id, "name": name, "endpoint_host": parsed.hostname, "status": "configured", "transport": str(entry.get("transport", "streamable-http"))})
    return result


def list_integrations() -> dict[str, Any]:
    configured = _configured_mcp_servers()
    items = [dict(item) for item in CATALOG]
    if configured:
        next(x for x in items if x["id"] == "mcp")["status"] = "configured"
    return {
        "integrations": items,
        "mcp_servers": configured,
        "security": {
            "secrets_exposed": False,
            "oauth_runtime_enabled": False,
            "user_authentication_enabled": False,
            "per_user_isolation_enabled": False,
            "remote_tool_execution": False,
            "writes_require_confirmation": True,
            "activation_blockers": [
                "User sign-in and per-user data isolation are not implemented.",
                "OAuth authorization-code + PKCE callbacks and state validation are not implemented.",
                "Encrypted per-user token storage and disconnect/revocation are not implemented.",
                "MCP transport execution and DNS/IP egress validation are not implemented.",
            ],
            "note": "Catalog and HTTPS allowlist metadata only. Connectors remain disabled until all required security controls are deployed and tested.",
        },
    }
