# App integrations and MCP connections

Lumen AI is designed to connect external apps through a connector layer, similar to ChatGPT apps/plugins. The current release adds a visible connector catalog at `GET /api/integrations`; **it does not yet authenticate with or call these services**.

## Planned connectors

| Connector | First capabilities | Permission policy |
|---|---|---|
| GitHub | Repositories, issues, pull requests, workflow status | Read-only first; confirm every write |
| Dropbox | Search/read files, save exports | Selected folders only |
| Notion | Search/read pages, create pages | Page-level permissions; confirm writes |
| Google Calendar | Read events, check availability, create events | Confirm create/update actions |
| Gmail | Search/read, draft replies | Draft-only by default; confirm sending |
| Figma / Canva | Read design context, create drafts, export | Least privilege; user-approved actions |
| MCP servers | Discover and invoke approved tools | Allowlist servers; review tool schemas and permissions |

## Required architecture before activation

1. OAuth authorization-code flow with PKCE where supported; never ask users to paste passwords into Lumen.
2. Store access/refresh tokens encrypted server-side. Never return secrets to the browser or Android WebView.
3. Request minimum scopes and support disconnect/revoke.
4. Keep per-user connector records and isolate every request by account. Do not enable connectors on a public multi-user deployment until authentication and tenant isolation exist.
5. Show each tool's name, description, requested scopes, and side effects before connection. Require confirmation for sending messages, modifying files, publishing, or other writes.
6. For MCP, allow only explicitly approved server URLs; block private-network/loopback destinations on hosted deployments, validate TLS, set timeouts and response limits, and treat tool output as untrusted data.
7. Log connector actions without logging tokens or private message contents.

## Current status

The web UI and API expose a catalog with all connectors marked `planned`. This is intentionally honest: no OAuth flow, live app connection, or MCP tool execution is enabled yet. The existing GitHub integration used to maintain this repository is not automatically available to the deployed Lumen app.

## References to evaluate

- [Model Context Protocol](https://modelcontextprotocol.io/) — interoperability standard for tool servers.
- [GitHub REST API](https://docs.github.com/en/rest) — repository and workflow operations.
- [Dropbox API](https://www.dropbox.com/developers/documentation/http/overview) — file access.
- [Notion API](https://developers.notion.com/) — workspace pages.
