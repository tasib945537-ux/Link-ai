# Open-source components reviewed for Lumen AI

This is a curated integration shortlist from GitHub repository searches and repository metadata. It is not a claim that these projects are already installed in Lumen AI. Prefer connecting to their documented APIs or running them as separate services; do not copy whole applications into this repository without a license and security review.

## Recommended building blocks

| Project | Best role in Lumen AI | License / note |
|---|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Separate image/media workflow server with API workflows | GPL-3.0; keep as a separate service and review model/node licenses |
| [InvokeAI](https://github.com/invoke-ai/InvokeAI) | Image generation, canvas and inpainting service | Apache-2.0 repository license; model licenses still vary |
| [Activepieces](https://github.com/activepieces/activepieces) | App automation and workflow execution | Check the current project and connector licenses before hosting |
| [n8n](https://github.com/n8n-io/n8n) | Large app-integration automation engine | Fair-code; not conventional OSI open source. Review its license and usage terms |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | Official Python MCP client/server protocol library | MIT |
| [Awesome MCP Servers](https://github.com/wong2/awesome-mcp-servers) | Discovery list for additional MCP integrations | Each listed server has its own license and security posture |
| [Browser Use](https://github.com/browser-use/browser-use) | Separate browser automation worker | MIT; browser sessions must be isolated |
| [Whisper](https://github.com/openai/whisper) | Speech-to-text / transcription worker | MIT; model compute required |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | Local text-to-speech worker | GPL-3.0; voice models have separate licenses |
| [Open WebUI](https://github.com/open-webui/open-webui) | Reference for multi-model chat and self-hosted model connectivity | Check current repository license and branding before reuse |

## Architecture recommendation

1. Keep Lumen AI as the main web app, API and Android companion.
2. Run media, browser, automation and audio projects as separate worker services.
3. Connect each worker through a small, typed adapter with health checks and timeouts.
4. Use MCP for tool discovery and invocation; use OAuth for user-owned third-party apps.
5. Add an App Store page that lists permissions, connection state, available tools and disconnect controls.
6. Require confirmation for messages, publishing, writes, deletes and other external side effects.
7. Keep a connector disabled until its authentication, token storage, audit logging and tests are complete.

## Suggested implementation order

- **First:** MCP client foundations and OAuth/token vault after user authentication is implemented.
- **Second:** GitHub, Drive, Dropbox and Notion read-only connectors.
- **Third:** Activepieces or n8n as a separate automation service.
- **Fourth:** ComfyUI and InvokeAI adapters for image/media tasks.
- **Fifth:** Whisper and Piper adapters for audio.
- **Sixth:** Browser Use as a separate, isolated browser worker.

## Important deployment reality

These projects are not a way to get unlimited cloud AI for free. They need a server, compute, storage, model downloads and maintenance. Some models, voice packs, custom nodes and app connectors have separate terms. A small Android phone should act as the client, not the main model host.
