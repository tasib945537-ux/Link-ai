from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

APP_NAME = "Lumen AI"
DEFAULT_BASE = os.getenv("MODEL_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
DEFAULT_MODEL = os.getenv("MODEL_NAME", "qwen2.5:3b")
DEFAULT_KEY = os.getenv("MODEL_API_KEY", "local-only")
ORIGINS = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "http://127.0.0.1:8000").split(",") if x.strip()]

def load_providers() -> list[dict[str, str]]:
    raw = os.getenv("PROVIDERS_JSON", "").strip()
    if not raw:
        return [{"id":"local","name":"Local model server","base_url":DEFAULT_BASE,"model":DEFAULT_MODEL,"api_key":DEFAULT_KEY}]
    try:
        items = json.loads(raw)
        if not isinstance(items, list) or not items:
            raise ValueError("PROVIDERS_JSON must be a non-empty JSON array")
        providers = []
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each provider must be an object")
            pid, name, base, model = (str(item.get(k, "")).strip() for k in ("id","name","base_url","model"))
            if not pid or not name or not base.startswith(("http://","https://")) or not model:
                raise ValueError("Provider requires id, name, http(s) base_url, and model")
            providers.append({"id":pid,"name":name,"base_url":base.rstrip("/"),"model":model,"api_key":str(item.get("api_key","local-only"))})
        return providers
    except (json.JSONDecodeError, ValueError) as exc:
        raise RuntimeError(f"Invalid PROVIDERS_JSON: {exc}") from exc

PROVIDERS = load_providers()
app = FastAPI(title=APP_NAME, version="0.3.0", description="Extensible multi-model AI workspace")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["Content-Type","Authorization"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    model: str | None = Field(default=None, max_length=120)
    provider_id: str = Field(default="local", min_length=1, max_length=80)
    system: str | None = Field(default=None, max_length=3000)

class ChatResponse(BaseModel):
    reply: str
    model: str
    provider: str

TOOLS: list[dict[str, Any]] = [
 {"id":"chat","name":"Multi-model chat","status":"ready","description":"Route chat to server-configured compatible model providers."},
 {"id":"provider-router","name":"Provider router","status":"ready","description":"Choose from configured local or hosted model endpoints."},
 {"id":"web-research","name":"Web research","status":"planned","description":"Search provider and citation pipeline are not connected yet."},
 {"id":"file-workspace","name":"File workspace","status":"planned","description":"Document parsing and export adapters are planned."},
 {"id":"code-workspace","name":"Code workspace","status":"planned","description":"Requires an isolated sandbox before code execution is enabled."},
 {"id":"image-studio","name":"Image studio","status":"planned","description":"Image model/provider adapter is not connected yet."},
 {"id":"video-studio","name":"Video studio","status":"planned","description":"Video services are not connected yet."},
 {"id":"android-companion","name":"Android / Termux","status":"starter","description":"Termux setup guide is included."}
]

@app.get("/api/health")
async def health():
    return {"ok":True,"app":APP_NAME,"version":"0.3.0"}

@app.get("/api/tools")
async def list_tools():
    return {"tools":TOOLS}

@app.get("/api/providers")
async def list_providers():
    return {"providers":[{"id":p["id"],"name":p["name"],"default_model":p["model"]} for p in PROVIDERS]}

@app.get("/api/models")
async def list_models():
    return {"providers":[{"id":p["id"],"name":p["name"],"default_model":p["model"]} for p in PROVIDERS]}

@app.post("/api/chat",response_model=ChatResponse)
async def chat(body:ChatRequest):
    provider=next((p for p in PROVIDERS if p["id"]==body.provider_id),None)
    if provider is None:
        raise HTTPException(404,"Unknown provider. Choose one from /api/providers.")
    model=body.model or provider["model"]
    messages=([{"role":"system","content":body.system}] if body.system else [])+[{"role":"user","content":body.message}]
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0,connect=8.0)) as client:
            response=await client.post(f'{provider["base_url"]}/chat/completions',
              json={"model":model,"messages":messages,"stream":False},
              headers={"Authorization":f'Bearer {provider["api_key"]}',"Content-Type":"application/json"})
            response.raise_for_status()
            data=response.json()
        reply=data["choices"][0]["message"]["content"]
        if not isinstance(reply,str):
            raise ValueError("Invalid model response")
        return ChatResponse(reply=reply,model=model,provider=provider["name"])
    except httpx.ConnectError as exc:
        raise HTTPException(503,"Model provider is unreachable. Check its server URL and status.") from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502,f'Model provider returned HTTP {exc.response.status_code}. Check provider/model configuration.') from exc
    except (KeyError,IndexError,ValueError) as exc:
        raise HTTPException(502,"Unsupported response from model provider.") from exc

WEB_INDEX=Path(__file__).resolve().parent.parent/"frontend"/"index.html"
@app.get("/",include_in_schema=False)
async def home():
    if not WEB_INDEX.is_file():
        raise HTTPException(404,"Web interface is not installed.")
    return FileResponse(WEB_INDEX)
