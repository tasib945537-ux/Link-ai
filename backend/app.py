from __future__ import annotations
import os
from pathlib import Path
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

APP_NAME = "Lumen AI"
MODEL_BASE_URL = os.getenv("MODEL_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:3b")
MODEL_API_KEY = os.getenv("MODEL_API_KEY", "local-only")
ORIGINS = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "http://127.0.0.1:8000").split(",") if x.strip()]
app = FastAPI(title=APP_NAME, version="0.2.0", description="Extensible multi-model AI workspace")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["Content-Type","Authorization"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    model: str | None = Field(default=None, max_length=120)
    system: str | None = Field(default=None, max_length=3000)

class ChatResponse(BaseModel):
    reply: str
    model: str
    provider: str

TOOLS: list[dict[str, Any]] = [
 {"id":"chat","name":"Multi-model chat","status":"ready","description":"Chat through a configured OpenAI-compatible model endpoint."},
 {"id":"provider-router","name":"Provider router","status":"ready","description":"Choose a model name on the configured compatible endpoint."},
 {"id":"web-research","name":"Web research","status":"planned","description":"Search provider and citation pipeline are not connected yet."},
 {"id":"file-workspace","name":"File workspace","status":"planned","description":"Document parsing and export adapters are planned."},
 {"id":"code-workspace","name":"Code workspace","status":"planned","description":"Requires an isolated sandbox before code execution is enabled."},
 {"id":"image-studio","name":"Image studio","status":"planned","description":"Image model/provider adapter is not connected yet."},
 {"id":"video-studio","name":"Video studio","status":"planned","description":"Video services are not connected yet."},
 {"id":"android-companion","name":"Android / Termux","status":"starter","description":"Termux setup guide is included."}
]

@app.get("/api/health")
async def health():
    return {"ok": True, "app": APP_NAME, "version": "0.2.0"}

@app.get("/api/tools")
async def list_tools():
    return {"tools": TOOLS}

@app.get("/api/models")
async def list_models():
    return {"provider":"OpenAI-compatible endpoint","default_model":MODEL_NAME,"base_url":MODEL_BASE_URL}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(body: ChatRequest):
    model = body.model or MODEL_NAME
    messages = ([{"role":"system","content":body.system}] if body.system else []) + [{"role":"user","content":body.message}]
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=8.0)) as client:
            response = await client.post(f"{MODEL_BASE_URL}/chat/completions",
                json={"model":model,"messages":messages,"stream":False},
                headers={"Authorization":f"Bearer {MODEL_API_KEY}","Content-Type":"application/json"})
            response.raise_for_status()
            data = response.json()
        reply = data["choices"][0]["message"]["content"]
        if not isinstance(reply,str): raise ValueError("Invalid model response")
        return ChatResponse(reply=reply,model=model,provider="OpenAI-compatible")
    except httpx.ConnectError as exc:
        raise HTTPException(503,"Model server is unreachable. Start it and check MODEL_BASE_URL.") from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502,f"Model server returned HTTP {exc.response.status_code}. Check model configuration.") from exc
    except (KeyError,IndexError,ValueError) as exc:
        raise HTTPException(502,"Unsupported response from model server.") from exc


WEB_INDEX = Path(__file__).resolve().parent.parent / "frontend" / "index.html"

@app.get("/", include_in_schema=False)
async def home():
    if not WEB_INDEX.is_file():
        raise HTTPException(404, "Web interface is not installed.")
    return FileResponse(WEB_INDEX)
