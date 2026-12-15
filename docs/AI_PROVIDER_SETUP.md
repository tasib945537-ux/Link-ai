# Connect an AI model to Lumen AI

The public Render web service is only the application host. It does not include GPU capacity or bundled model weights, so a healthy website does not mean an AI model is running.

## Option A: connect an OpenAI-compatible provider

In Render Dashboard → lumen-ai-web → Environment, add PROVIDERS_JSON as a JSON array. Keep API keys in Render environment variables only; never paste them into the browser, GitHub source, or a public chat.

Example format (replace all sample values with a provider endpoint and model you are authorized to use):

```json
[
  {
    "id": "my-model",
    "name": "My model",
    "base_url": "https://YOUR-OPENAI-COMPATIBLE-ENDPOINT/v1",
    "model": "YOUR-MODEL-ID",
    "api_key": "YOUR_SECRET_KEY"
  }
]
```

For a local Ollama-compatible server, api_key can be a placeholder if the server does not require authentication, but base_url must be reachable by Render over HTTPS. Do not expose an unauthenticated Ollama port directly to the public internet. Use a private authenticated tunnel or a secured gateway. A phone's 127.0.0.1 is the phone itself and cannot be reached by Render.

Save the variable and let Render deploy. Then check /api/health for ai_ready: true and a nonzero provider count, /api/providers for the configured provider (without its secret), and send a test message in the workspace.

## Important limitations

- Free cloud inference is not guaranteed. Model providers may require accounts, API keys, usage limits, or payment.
- The Render free web service is not a practical place to host model weights or GPU inference.
- SQLite on an ephemeral free web-service filesystem is not durable across all redeploys/restarts. Use a dedicated Lumen AI database or persistent disk before relying on chat history. Do not reuse a database belonging to another app.
- The app catalog is not the same as a live OAuth connection. Each Google, Microsoft, GitHub, Notion, Dropbox, and other integration needs its own registered OAuth application, redirect URI, scopes, token encryption, and user-consent flow.
- MCP tool execution and arbitrary code execution remain disabled until authentication, per-user authorization, network egress controls, isolation, and audit logging are deployed.

## Security checklist

1. Keep PROVIDERS_JSON and all OAuth secrets in the hosting provider's secret environment settings.
2. Use HTTPS endpoints and provider-side restrictions.
3. Never return credentials from /api/providers, /api/health, or /api/integrations.
4. Add user authentication and per-user conversation ownership before opening the service to private user data.
5. Deploy a separate durable database and test backup/restore before storing important chats.