# Lumen AI service architecture

The web/API service is not a safe place to run arbitrary code or store user uploads permanently. The intended deployment separates components:

- **API/web:** FastAPI app; validates requests and serves the web UI.
- **Database:** SQLite for local development; PostgreSQL for multi-user production.
- **Search:** self-hosted SearXNG or a configured search provider.
- **Files:** local development storage; production object storage with per-user access controls.
- **Code runner:** separate disposable container, no network, CPU/memory/time limits, non-root, read-only base filesystem.
- **Media:** separately configured image/video/audio model services.
- **Android:** native companion talks only to authenticated API endpoints.

Do not deploy the development API publicly until authentication, request throttling, secure secrets, file quotas, and account isolation are added.
