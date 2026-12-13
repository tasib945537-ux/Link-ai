from __future__ import annotations
import json
import os
import re
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field
from PIL import Image, UnidentifiedImageError
from backend import storage, documents
from backend.search import search_web
from backend.file_reader import extract_document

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
app = FastAPI(title=APP_NAME, version="0.4.0", description="Extensible multi-model AI workspace")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["Content-Type","Authorization"])

@app.on_event("startup")
async def startup():
    storage.init_db()

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    model: str | None = Field(default=None, max_length=120)
    provider_id: str = Field(default="local", min_length=1, max_length=80)
    system: str | None = Field(default=None, max_length=3000)

class ChatResponse(BaseModel):
    reply: str
    model: str
    provider: str

class ConversationCreate(BaseModel):
    title: str = Field(default="New chat", max_length=120)

class MessageCreate(BaseModel):
    role: str = Field(pattern="^(user|assistant|system)$")
    content: str = Field(min_length=1, max_length=30000)

class ExportRequest(BaseModel):
    format: str = Field(pattern="^(pdf|docx|xlsx|zip)$")
    title: str = Field(default="Lumen AI export", max_length=160)
    text: str = Field(default="", max_length=250000)
    rows: list[list[str]] = Field(default_factory=list, max_length=5000)
    files: dict[str,str] = Field(default_factory=dict)

TOOLS: list[dict[str, Any]] = [
 {"id":"chat","name":"Multi-model chat","status":"ready","description":"Route chat to server-configured compatible model providers."},
 {"id":"provider-router","name":"Provider router","status":"ready","description":"Choose from configured local or hosted model endpoints."},
 {"id":"conversation-store","name":"Chat history","status":"ready","description":"Local SQLite conversation storage for a single-server installation."},
 {"id":"document-tools","name":"PDF / DOCX / XLSX / ZIP import and export","status":"ready","description":"Extract text from common documents and generate downloadable exports."},
 {"id":"gif-maker","name":"GIF maker","status":"ready","description":"Create animated GIFs from uploaded image frames."},
 {"id":"web-research","name":"Web research","status":"configurable","description":"Requires a trusted SearXNG JSON endpoint via SEARXNG_URL."},
 {"id":"code-workspace","name":"Code workspace","status":"planned","description":"Code runner remains disabled until a separately isolated sandbox service is deployed."},
 {"id":"image-studio","name":"Image studio","status":"planned","description":"Image generation/editing provider is not connected yet."},
 {"id":"video-studio","name":"Video studio","status":"planned","description":"Video services are not connected yet."},
 {"id":"audio-studio","name":"Audio studio","status":"planned","description":"Speech services are not connected yet."},
 {"id":"android-companion","name":"Android / Termux","status":"starter","description":"Termux setup guide is included; native APK is not yet built."},
 {"id":"integrations-hub","name":"App integrations hub","status":"starter","description":"Connector catalog and permission policy are available; OAuth/MCP connections are not active yet."}
]

@app.get("/api/health")
async def health():
    return {"ok":True,"app":APP_NAME,"version":"0.4.0"}

@app.get("/api/tools")
async def list_tools():
    return {"tools":TOOLS}

@app.get("/api/integrations")
async def list_integrations():
    return {"integrations":[{"id":"github","name":"GitHub","category":"Developer","status":"planned","capabilities":["Repositories","Issues and pull requests","Workflow status"],"access":"Read-only first; write actions require explicit confirmation."},{"id":"dropbox","name":"Dropbox","category":"Files","status":"planned","capabilities":["Search files","Read documents","Save exports"],"access":"Only selected folders and files."},{"id":"notion","name":"Notion","category":"Workspace","status":"planned","capabilities":["Search workspace","Read pages","Create pages"],"access":"Page-level permissions; confirm writes."},{"id":"google-calendar","name":"Google Calendar","category":"Productivity","status":"planned","capabilities":["Read events","Check availability","Create events"],"access":"Confirm before creating or changing events."},{"id":"gmail","name":"Gmail","category":"Communication","status":"planned","capabilities":["Search email","Read messages","Draft replies"],"access":"Draft-only by default; sending requires confirmation."},{"id":"figma","name":"Figma","category":"Design","status":"planned","capabilities":["Read design context","Export assets","Create design drafts"],"access":"Use least-privilege file access."},{"id":"canva","name":"Canva","category":"Design","status":"planned","capabilities":["Create designs","Edit drafts","Export files"],"access":"User-approved design actions."},{"id":"mcp","name":"MCP app connections","category":"Extensibility","status":"planned","capabilities":["Connect compatible tool servers","Discover tools","Call approved tools"],"access":"Allowlisted servers only; inspect tool permissions before enabling."}]}

@app.get("/api/providers")
async def list_providers():
    return {"providers":[{"id":p["id"],"name":p["name"],"default_model":p["model"]} for p in PROVIDERS]}

@app.get("/api/models")
async def list_models():
    return await list_providers()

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

@app.get("/api/conversations")
async def conversations():
    return {"conversations":storage.list_conversations()}

@app.post("/api/conversations")
async def create_conversation(body:ConversationCreate):
    return {"id":storage.create_conversation(body.title)}

@app.get("/api/conversations/{conversation_id}")
async def read_conversation(conversation_id:int):
    data=storage.get_conversation(conversation_id)
    if data is None:
        raise HTTPException(404,"Conversation not found.")
    return data

@app.post("/api/conversations/{conversation_id}/messages")
async def append_message(conversation_id:int,body:MessageCreate):
    try:
        storage.add_message(conversation_id,body.role,body.content)
    except LookupError as exc:
        raise HTTPException(404,str(exc)) from exc
    return {"ok":True}

@app.post("/api/search")
async def web_search(payload:dict[str,Any]):
    query=str(payload.get("query","")).strip()
    if not query or len(query)>400:
        raise HTTPException(422,"Search query must be 1–400 characters.")
    return await search_web(query,int(payload.get("limit",8)))

@app.post("/api/files/read")
async def read_file(file:UploadFile=File(...)):
    raw=await file.read(10*1024*1024+1)
    await file.close()
    return extract_document(file.filename or "upload.bin",raw)

@app.post("/api/files/export")
async def export_file(body:ExportRequest):
    safe_title=re.sub(r"[^A-Za-z0-9._-]+","-",body.title).strip("-")[:80] or "lumen-export"
    if body.format=="pdf":
        data=documents.make_pdf(body.title,body.text); filename=safe_title+".pdf"; mime="application/pdf"
    elif body.format=="docx":
        data=documents.make_docx(body.title,body.text); filename=safe_title+".docx"; mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    elif body.format=="xlsx":
        data=documents.make_xlsx(body.title,body.rows); filename=safe_title+".xlsx"; mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        if not body.files or len(body.files)>100:
            raise HTTPException(422,"ZIP needs 1–100 text files.")
        out=BytesIO()
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as archive:
            for name,content in body.files.items():
                clean=Path(name).name
                if not clean or clean in {".",".."} or len(content)>500000:
                    raise HTTPException(422,"Invalid file name or file is too large.")
                archive.writestr(clean,content)
        data=out.getvalue(); filename=safe_title+".zip"; mime="application/zip"
    return StreamingResponse(BytesIO(data),media_type=mime,headers={"Content-Disposition":f'attachment; filename="{filename}"'})

@app.post("/api/media/gif")
async def create_gif(frames:list[UploadFile]=File(...),duration_ms:int=400):
    if len(frames)<2 or len(frames)>24:
        raise HTTPException(422,"Upload 2–24 image frames.")
    duration=max(80,min(int(duration_ms),2000))
    images=[]
    try:
        for item in frames:
            raw=await item.read(5*1024*1024+1)
            if len(raw)>5*1024*1024:
                raise HTTPException(413,"Each frame must be 5 MB or smaller.")
            image=Image.open(BytesIO(raw))
            if image.width < 1 or image.height < 1 or image.width * image.height > 16_000_000:
                raise HTTPException(413,"Image dimensions are too large.")
            image.load()
            images.append(image.convert("RGBA"))
    except (UnidentifiedImageError,OSError) as exc:
        raise HTTPException(415,"One of the uploaded frames is not a supported image.") from exc
    finally:
        for item in frames:
            await item.close()
    target=images[0].size
    normalized=[]
    for image in images:
        frame=image.copy()
        frame.thumbnail(target)
        canvas=Image.new("RGBA",target,(255,255,255,255))
        canvas.alpha_composite(frame,((target[0]-frame.width)//2,(target[1]-frame.height)//2))
        normalized.append(canvas.convert("P",palette=Image.Palette.ADAPTIVE))
    out=BytesIO()
    normalized[0].save(out,format="GIF",save_all=True,append_images=normalized[1:],duration=duration,loop=0,optimize=True)
    return StreamingResponse(BytesIO(out.getvalue()),media_type="image/gif",headers={"Content-Disposition":'attachment; filename="lumen-animation.gif"'})

WEB_INDEX=Path(__file__).resolve().parent.parent/"frontend"/"index.html"
@app.get("/",include_in_schema=False)
async def home():
    if not WEB_INDEX.is_file():
        raise HTTPException(404,"Web interface is not installed.")
    return FileResponse(WEB_INDEX)
