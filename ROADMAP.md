# Lumen AI roadmap

## Implemented in repository
- [x] Modular FastAPI and responsive web workspace
- [x] Configurable OpenAI-compatible multi-provider chat routing
- [x] Local SQLite conversation history API
- [x] PDF, DOCX, XLSX and ZIP import/export
- [x] GIF maker from uploaded image frames
- [x] SearXNG search adapter and local Docker Compose setup
- [x] Coding assistant UI (draft/review only; no code execution)
- [x] Android companion source and APK build workflow
- [x] Backend tests and CI workflow

## Next implementation
- [ ] Verify GitHub Actions test and APK build results
- [ ] Add secure authentication and per-user data isolation
- [ ] Add PostgreSQL storage and backup/restore for hosted deployments
- [x] Add PDF/DOCX/XLSX/TXT/MD/CSV/JSON text extraction
- [x] Add app integration catalog and MCP server allowlist metadata foundation
- [ ] Implement authenticated OAuth connections and encrypted per-user token storage
- [ ] Implement MCP Streamable HTTP client, tool discovery and user-approved calls
- [ ] Add app-specific GitHub, Drive, Dropbox, Notion, Gmail, Calendar, Figma and Canva connectors
- [ ] Add Activepieces automation adapter
- [ ] Add browser page reader with citations
- [ ] Add isolated code-runner service after security review
- [ ] Add ComfyUI image generation adapter
- [ ] Add InvokeAI image workflow adapter
- [ ] Add FFmpeg video processing workflow
- [ ] Add Whisper-compatible transcription and TTS adapter
- [ ] Add Android file upload/download and native sharing
- [x] Add app integrations catalog and permission policy UI (connections still planned)
- [ ] Implement GitHub OAuth integration (read-only first, confirmed writes)
- [ ] Implement MCP client with server allowlisting and tool permission review
- [ ] Add Dropbox, Notion, Google Calendar, Gmail, Figma and Canva OAuth connectors

## Provider reality
There is no single reliable free endpoint for every premium model and media tool. Local open models avoid personal API keys but require capable hardware. Hosted providers may have quotas, accounts, tokens, or costs. Disconnected tools must remain clearly labelled.
