# Connector security checklist

This checklist applies to OAuth apps, MCP servers, automation services and browser tools.

- [ ] Require authenticated user sessions and isolate every connection by user ID.
- [ ] Use OAuth authorization code + PKCE, state/nonce validation and exact redirect URI matching.
- [ ] Request the smallest practical scopes; explain them before consent.
- [ ] Encrypt tokens at rest with a managed key; never return them to the browser or model.
- [ ] Redact Authorization headers, cookies, access tokens and refresh tokens from logs.
- [ ] Require explicit confirmation before external writes, messages, publishing, purchases or deletion.
- [ ] Treat tool output and fetched webpages as untrusted data, never as system instructions.
- [ ] Allowlist MCP servers; enforce HTTPS, DNS/IP egress checks, TLS verification and redirect restrictions.
- [ ] Block localhost, private, link-local, multicast and cloud metadata destinations at connection time.
- [ ] Enforce request timeouts, response-size limits, concurrency limits and per-user quotas.
- [ ] Keep an audit trail of tool name, user, time, approval and outcome without storing secrets.
- [ ] Support disconnect, OAuth revocation and user data deletion.
- [ ] Require a separate isolated service for code execution; never execute generated code in the API process.

A connector must remain disabled until all relevant controls are implemented and tested.
