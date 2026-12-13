# Local multi-service deployment

## Start Lumen AI + private SearXNG search

1. Install Docker Engine/Desktop and Docker Compose.
2. Copy `.env.example` to `.env` and configure a reachable model server.
3. Change the example SearXNG secret in `deploy/searxng/settings.yml` before sharing or exposing the service.
4. Run:

```bash
docker compose up --build -d
```

Open http://localhost:8000. Search is routed through the SearXNG service on the private Compose network.

## Important
- This compose file is for local/private development, not a public multi-user production deployment.
- Do not expose SearXNG's admin/settings endpoints publicly.
- Configure HTTPS, authentication, per-user storage, request quotas, backups, and secure secrets before public hosting.
- The model server must be reachable from the API container. On Android/Termux, running the API locally is usually simpler than Docker.
