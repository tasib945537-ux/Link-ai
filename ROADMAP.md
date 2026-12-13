# Lumen AI roadmap

## Milestone 1 — foundation
- [x] Repository and product identity
- [x] FastAPI service and responsive web shell
- [x] OpenAI-compatible model endpoint
- [x] Tool availability catalogue
- [x] Termux setup guide
- [ ] Automated tests and CI validation
- [ ] Verify deployment and health check

## Milestone 2 — multi-model
- Provider adapters for local Ollama-compatible and hosted OpenAI-compatible endpoints
- Model picker, provider health checks, streaming, and conversation history
- Per-model capability metadata and routing profiles

## Milestone 3 — productivity tools
- Web research with citations
- PDF/document reading and export
- ZIP creator and project file manager
- Coding assistant with patch/diff preview
- Sandboxed code execution in an isolated service
- GitHub repository browsing and user-approved commits

## Milestone 4 — media
- Image generation/editing adapters
- GIF creation from original or user-provided assets
- Video generation/editing adapters
- Speech-to-text and text-to-speech

## Milestone 5 — clients and operations
- Android companion app and Termux helpers
- Authentication, roles, rate limits, and audit logs
- Persistent database, encrypted secrets, backups, monitoring, deployment automation

## Provider reality
There is no single reliable free endpoint for every premium model and media tool. Local open models avoid personal API keys but require capable hardware. Hosted services may have quotas and costs. The UI must label disconnected tools honestly.
