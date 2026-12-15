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


## Conversation database configuration

The conversation store supports SQLite for local development and PostgreSQL for hosted deployments. Set the Render environment variable `DATABASE_URL` to a dedicated PostgreSQL connection URL to activate PostgreSQL; the application creates the required conversation and message tables at startup. Keep the URL private and use a database dedicated to Lumen AI. Do not point this setting at another app's database. If `DATABASE_URL` is absent, the app uses the local SQLite file at `LUMEN_DB_PATH` (default: `data/lumen.sqlite3`).

The repository change adds PostgreSQL support but does not provision a database or migrate existing SQLite records. Before production use, provision a separate database, add its private URL in Render, deploy, then export/import or run a planned migration for any existing conversation history. Render's ephemeral filesystem does not provide durable SQLite storage across replacement/redeploys.


## Chat backup and restore

The Tools & files page includes JSON chat backup and restore. The endpoints are protected by a server-side bearer token:

- Set a long, unique `LUMEN_BACKUP_TOKEN` in the Render service environment.
- Enter that token in the backup panel to export or restore.
- Export creates a portable JSON snapshot of conversations and messages.
- Restore **replaces all current conversations**; export the current data first.
- The token is never included in API responses. Do not commit it or share the backup file publicly.

If the token is not configured, backup endpoints stay disabled. This token protects backup operations only; it does not yet provide full user login or per-user isolation for the entire application.


## Step 3 connector readiness update

The API now reports explicit security readiness flags and activation blockers, and the Apps & connections page displays them. The catalog is still metadata only: no listed service is connected by virtue of appearing in the catalog.

Live OAuth/MCP activation is intentionally blocked until Lumen has user sign-in, per-user connection isolation, OAuth authorization-code + PKCE with state validation, encrypted token storage, disconnect/revocation, and outbound MCP DNS/IP validation. These controls must be implemented and tested before any connector can be enabled. Client IDs and secrets, where required, belong in private server environment variables and must never be pasted into chat or committed to Git.
