# Local multi-service deployment

## Start Lumen AI with its own local model and private search

This setup runs Lumen AI, Ollama, and SearXNG in Docker Compose. Chat inference runs on the machine hosting Ollama, so it does not consume a third-party AI provider's shared request quota. It is not unlimited in hardware capacity: speed and model size depend on available RAM, CPU/GPU, and disk space.

1. Install Docker Engine/Desktop and Docker Compose.
2. Copy `.env.example` to `.env`.
3. Start the services:

```bash
docker compose up --build -d
```

4. Download the default model into the Ollama volume:

```bash
docker compose exec ollama ollama pull qwen2.5:3b
```

5. Open http://localhost:8000. The first model download can take time. Select a different Ollama model by changing `OLLAMA_MODEL` in `.env`, then recreate the API service and pull that model.

Search is routed through the private SearXNG service on the Compose network.

## Use an existing Ollama installation instead

Run Ollama on the same machine, pull a model, and set `MODEL_BASE_URL=http://host.docker.internal:11434/v1` for Docker-based API deployments. On Linux, host-gateway support may need to be configured for `host.docker.internal`.

## Important limits and hosted deployment

- Local inference avoids third-party API request quotas, but is limited by your own hardware, electricity, bandwidth, and storage.
- A small model such as Qwen 2.5 3B is a practical starting point; larger models need substantially more memory and may run slowly on CPU.
- The free Render web service is not a suitable place to run Ollama model weights. Keep the web/API service separate and point it at a secured, reachable Ollama host if you want hosted access.
- Do not expose Ollama's port 11434 or SearXNG's admin/settings endpoints publicly. Put remote inference behind HTTPS and authentication/network restrictions.
- This Compose setup is for local/private use, not a public multi-user production deployment.
- Authentication, per-user data isolation, production backups, and a hardened remote inference gateway are still required before public multi-user use.
