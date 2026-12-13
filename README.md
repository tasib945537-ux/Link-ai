# Lumen AI — Master Multi-AI

**Repository:** Link-ai · **Product:** Lumen AI  
**Tagline:** One workspace. Many models. More ways to build.

Lumen AI is an extensible, self-hostable multi-model AI workspace. This first milestone includes a web chat, a provider endpoint, a capability catalogue, and Termux setup guidance. It is a foundation—not a claim that every planned service is already connected.

## Included in this foundation
- FastAPI backend with health, model, tool, and chat endpoints.
- OpenAI-compatible local model connection (local inference can work without a personal API key).
- Responsive web interface.
- Explicit tool availability labels.
- Render starter configuration and GitHub Actions tests.
- Termux setup instructions.

## Run locally
Requires Python 3.11+ and a running OpenAI-compatible model endpoint.

```bash
python -m venv .venv
# Termux/Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. Set `MODEL_BASE_URL` and `MODEL_NAME` in `.env` to match your model server.

## Termux
See [docs/TERMUX.md](docs/TERMUX.md). The scripts only prepare the project environment and run the development server. They do not root the phone or execute arbitrary user-supplied commands.

## Roadmap
See [ROADMAP.md](ROADMAP.md) for multi-provider routing, web research, document tools, safe coding workspace, GitHub integration, image/video/GIF adapters, and Android client plans.

## Important limitations
- No model weights are included.
- Local inference requires compatible hardware; hosted inference may have quotas or costs.
- Search, media generation, speech, and external services need separate providers and permissions.
- Never commit API keys or expose an unauthenticated model endpoint publicly.
- Authentication, persistent storage, rate limits, sandboxing, and production hardening are not complete yet.

## License
MIT — see [LICENSE](LICENSE).
