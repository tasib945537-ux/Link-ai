# AI provider options for Lumen AI

Lumen AI uses a server-side provider list. Provider URLs and credentials belong in server environment variables, never in browser JavaScript or committed files.

## No personal API key: local inference
- **Ollama local server**: local OpenAI-compatible endpoint at `http://127.0.0.1:11434/v1`. Local requests do not need a personal API key; the compatibility client may send a placeholder value that the local server ignores.
- **llama.cpp server**: can expose a local OpenAI-compatible endpoint when started with its server mode.
- Local inference uses the computer's RAM/CPU/GPU. A mobile phone may be too limited for larger models; a PC on the same trusted network can host the model.

## Optional hosted providers
- **OpenRouter**: one API interface for multiple model providers. Some models have free variants, but they can be rate-limited and availability can change. An account/API token is still needed for API calls.
- **Hugging Face Inference Providers**: unified access to many hosted text, image, video, audio and embedding models. Requires a Hugging Face token; usage can be pay-as-you-go or covered by applicable account credits.
- Other OpenAI-compatible endpoints can be added using the same provider configuration.

## Configure multiple providers
Set `PROVIDERS_JSON` in the backend hosting environment. Example only—replace the URLs, model IDs, and secrets with your own provider settings:

```json
[
  {
    "id": "local",
    "name": "Local Ollama",
    "base_url": "http://127.0.0.1:11434/v1",
    "model": "qwen2.5:3b",
    "api_key": "local-only"
  },
  {
    "id": "hosted-example",
    "name": "Hosted compatible provider",
    "base_url": "https://provider.example/v1",
    "model": "provider/model-name",
    "api_key": "SET_THIS_AS_A_PRIVATE_SERVER_SECRET"
  }
]
```

The sample hosted URL is deliberately fictional. Do not paste secrets into GitHub source files, frontend settings, screenshots, or public issue reports.

## Media and other tools
Text chat, image generation, video generation, speech, document OCR, search, and code execution are different capabilities. They require separate models/services and permission handling. A model being listed in a provider catalogue does not automatically mean every capability is supported.

## Sources
- Ollama local OpenAI-compatible API: https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx
- Hugging Face Inference Providers: https://huggingface.co/docs/inference-providers/index
- OpenRouter free model catalogue and limits: https://openrouter.ai/collections/free-models/
