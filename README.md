# Lumen AI — Master Multi-AI

**Repository:** [Link-ai](https://github.com/tasib945537-ux/Link-ai) · **Product:** Lumen AI  
**Tagline:** One workspace. Many models. More ways to build.

Lumen AI is a modular, self-hostable AI workspace. Current modules include multi-provider chat routing, local SQLite chat history, PDF/DOCX/XLSX/ZIP exports, GIF assembly from user-supplied image frames, configurable SearXNG search, and a lightweight Android companion client, plus an integration catalog and MCP server allowlist foundation.

## Current capabilities
- FastAPI backend and responsive web workspace.
- Server-configured OpenAI-compatible model providers. Hosted deployments explicitly report when no model endpoint is connected; a successful health check does not mean AI inference is active.
- SQLite conversation storage for a single-server/local installation.
- PDF, DOCX, XLSX and ZIP import/export endpoints, including bounded text extraction from PDF, DOCX, XLSX, TXT, Markdown, CSV and JSON.
- GIF creation from 2–24 uploaded image frames.
- Optional SearXNG web search adapter.
- App integration catalog and secure MCP server metadata allowlist (OAuth and remote tool execution are not active yet).
- Coding assistant through the selected chat model (does not execute code).
- Android HTTPS WebView companion with the hosted workspace URL preconfigured and debug APK workflow.
- Docker Compose starter for local API + SearXNG.

## Run locally (Python 3.11+)
```bash
python -m venv .venv
# Termux/Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. Configure `MODEL_BASE_URL` and `MODEL_NAME` for a reachable model server. Set `SEARXNG_URL` to a trusted SearXNG JSON endpoint to enable search.

## Docker Compose
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). `docker compose up --build -d` starts the API and a private SearXNG service for local development.

## Android companion
See [docs/ANDROID.md](docs/ANDROID.md). The GitHub Actions workflow builds a debug APK artifact; it is not a Play Store release. The companion opens the hosted Lumen AI web workspace by default.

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
- [App integrations and MCP](docs/INTEGRATIONS.md)
- [Open-source components reviewed](docs/OPEN_SOURCE_COMPONENTS.md)
- [Connector security checklist](docs/CONNECTOR_SECURITY.md)

## Not yet connected
Image generation/editing, video generation/editing, speech-to-text, text-to-speech, and an isolated code execution sandbox still need separate providers/services. The code assistant drafts/reviews code but never executes it. OAuth authorization, per-user connection storage, live MCP tool execution, authentication, multi-user access isolation, production storage, quotas, and public-deployment hardening are also not complete.

## Important
No model weights are included. The current hosted Render service has no AI inference provider connected yet. Local inference requires capable hardware; hosted providers may require accounts, tokens, quotas, or payment. Free hosted inference is not guaranteed and generally has provider-specific limits. Never commit API keys. Do not expose this development service publicly without authentication and security review.

## License
MIT — see [LICENSE](LICENSE).


## Hosted AI model setup

See [AI Provider Setup](docs/AI_PROVIDER_SETUP.md) for configuring a secured OpenAI-compatible provider, checking model readiness, and understanding hosted inference and persistence limitations. Chat requests now include recent conversation turns when a conversation ID is supplied.
