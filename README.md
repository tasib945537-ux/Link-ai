# Lumen AI — Master Multi-AI

**Repository:** [Link-ai](https://github.com/tasib945537-ux/Link-ai) · **Product:** Lumen AI  
**Tagline:** One workspace. Many models. More ways to build.

Lumen AI is a modular, self-hostable AI workspace. Current modules include multi-provider chat routing, local SQLite chat history, PDF/DOCX/XLSX/ZIP exports, GIF assembly from user-supplied image frames, configurable SearXNG search, and a lightweight Android companion client, plus an integration catalog and MCP server allowlist foundation.

## Current capabilities
- FastAPI backend and responsive web workspace.
- Configurable OpenAI-compatible model providers.
- Docker Compose starter that runs Lumen API, a private Ollama inference server, and SearXNG.
- SQLite conversation storage for a single-server/local installation.
- PDF, DOCX, XLSX and ZIP import/export endpoints, including bounded text extraction from PDF, DOCX, XLSX, TXT, Markdown, CSV and JSON.
- GIF creation from 2–24 uploaded image frames.
- Optional SearXNG web search adapter.
- App integration catalog and secure MCP server metadata allowlist (OAuth and remote tool execution are not active yet).
- Coding assistant through the selected chat model (does not execute code).
- Android HTTPS WebView companion with the hosted workspace URL preconfigured and debug APK workflow.

## Run locally with self-hosted AI (Docker Compose)

1. Install Docker Engine/Desktop and Docker Compose.
2. Copy `.env.example` to `.env`.
3. Run `docker compose up --build -d`.
4. Download the default local model: `docker compose exec ollama ollama pull qwen2.5:3b`.
5. Open http://localhost:8000.

This runs model inference on your own computer/server, avoiding third-party AI API request quotas. It is not unlimited: your own hardware, memory, speed, disk, and electricity are the limits. See [local deployment guide](docs/DEPLOYMENT.md).

## Hosted service
The existing Render web service can host the web/API layer, but its free instance is not suitable for running large model weights. To use your own inference with the hosted site, a separately hosted Ollama machine must be securely reachable and configured as the model endpoint. Do not expose Ollama directly to the public internet.

## Android companion
See [docs/ANDROID.md](docs/ANDROID.md). The companion opens the hosted Lumen AI web workspace by default; the APK workflow builds a debug APK artifact.

## Guides
- [File import/export guide](docs/FILE-TOOLS.md)
- [AI provider configuration](docs/AI-PROVIDERS.md)
- [Web search setup](docs/WEB-SEARCH.md)
- [Media providers and current status](docs/MEDIA-PROVIDERS.md)
- [Coding workspace and sandbox security](docs/CODE-WORKSPACE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Feature matrix](docs/FEATURE-MATRIX.md)
- [Termux setup](docs/TERMUX.md)
- [App integrations and MCP connection plan](docs/INTEGRATIONS.md)
- [Roadmap](ROADMAP.md)
- [Open-source components reviewed](docs/OPEN_SOURCE_COMPONENTS.md)
- [Connector security checklist](docs/CONNECTOR_SECURITY.md)

## Not yet connected
AI image generation/editing, video generation/editing, speech-to-text, text-to-speech, and an isolated code execution sandbox still need separate providers/services. OAuth authorization, per-user connection storage, live MCP tool execution, authentication, multi-user access isolation, production storage, quotas, and public-deployment hardening are not complete.

## Important
No model weights are included in the repository; Ollama downloads them to its own persistent Docker volume. Hosted free inference is not guaranteed and generally has provider-specific limits. Never commit API keys. Do not expose this development service publicly without authentication and security review.

## License
MIT — see [LICENSE](LICENSE).
