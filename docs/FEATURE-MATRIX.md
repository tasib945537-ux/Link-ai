# Lumen AI feature matrix

This matrix distinguishes code already present from integrations that still need implementation.

| Area | Current state | Next implementation |
|---|---|---|
| AI chat | Ready when a compatible model server is configured | Streaming, chat history, attachments |
| Multiple AI providers | Server-configurable provider list and picker | Provider health checks, model catalogue, failover |
| Reasoning models | Can select a configured reasoning-capable model | Model-specific reasoning controls and UI |
| Web search | Planned | Search connector, page reader, citations |
| Browser automation | Planned | User-approved browser workflows with permission boundaries |
| Coding assistant | Planned | Repo context, code explanation, patch/diff review |
| Code execution | Not enabled | Isolated sandbox with resource/time limits |
| Languages | Can discuss/code through the chosen model | Dedicated syntax tools/tests for Python, JS/TS, Java/Kotlin, C/C++, C#, Go, Rust, PHP, Ruby, Swift, SQL, HTML/CSS, Bash and more |
| Git/GitHub | GitHub repository is the source host | Repo browser, branch/commit review, approved writes and Actions status |
| Termux | Setup guide included | Project manager, safe local commands, log viewer |
| Files | Planned | PDF, DOCX, XLSX, CSV, TXT, Markdown, ZIP import/export |
| Image | Planned | Image generation/editing provider adapter |
| GIF | Planned | GIF assembly from original/user-owned frames |
| Video | Planned | Video editing/generation provider adapter |
| Audio | Planned | Speech recognition, transcription, text-to-speech |
| OCR/translation | Planned | Page OCR, translation, layout-preserving output |
| Android app | Planned | Native companion with secure backend connection |
| Accounts/cloud sync | Not implemented | Authentication, database, backups, encrypted secrets |

## Recommended architecture
1. **Web client** — responsive workspace and provider selector.
2. **API gateway** — validates requests, applies rate limits, routes to providers.
3. **Provider adapters** — local Ollama/llama.cpp and optional hosted APIs.
4. **Tool services** — search, files, media, and GitHub; each isolated behind a narrow API.
5. **Sandbox workers** — run code in disposable isolated environments, never in the public API process.
6. **Storage** — user-owned conversations/files with access controls and export/delete controls.

## Safety and deployment gates
Before public deployment, add authentication, request limits, abuse controls, secure secret storage, logging without leaking prompts/secrets, and per-user quotas. Never expose an unauthenticated shell or arbitrary code runner. The Render file is a deployment template, not proof of a live deployment.
