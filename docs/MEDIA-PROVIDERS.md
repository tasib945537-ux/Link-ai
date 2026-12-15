# Image, video, and audio providers

These media capabilities are separate from text chat. A chat model endpoint does not automatically generate images, video, or speech.

## Local-first options
- **ComfyUI** can host image-generation workflows locally. Connect through a dedicated adapter after choosing and reviewing a workflow.
- **FFmpeg** supports local video/audio transformations and GIF encoding; it does not generate video by itself.
- **Whisper-compatible speech recognition** can transcribe audio locally when model and hardware are available.
- **Piper-compatible TTS** can provide local speech synthesis where supported.

## Hosted options
Hugging Face Inference Providers and other media providers may offer image, audio, and video models. They can require accounts, access tokens, quotas, and paid usage. Configure secrets only on the server.

## Current repository status
- GIF creation from uploaded image frames is implemented in the API.
- Image generation/editing is not yet connected.
- Video generation/editing is not yet connected.
- Audio transcription and speech generation are not yet connected.

Check privacy and retention policies before sending private photos, voices, or documents to third-party services.


## Configurable provider APIs

The backend exposes OpenAI-compatible media endpoints. Configure credentials only in the private Render environment or local `.env` file:

- `IMAGE_BASE_URL`: trusted image API base URL, usually ending in `/v1`.
- `IMAGE_API_KEY`: image provider token.
- `IMAGE_MODEL`: image generation model ID.
- `AUDIO_BASE_URL`: trusted audio API base URL, usually ending in `/v1`.
- `AUDIO_API_KEY`: audio provider token.
- `STT_MODEL`: transcription model ID for `POST /api/media/audio/transcribe`.
- `TTS_MODEL`: speech model ID for `POST /api/media/audio/speech`.
- `TTS_VOICE`: optional voice ID; defaults to `alloy`.

The UI never asks for or stores provider keys. The API accepts bounded uploads and fixed request paths, and reports unavailable features when configuration is missing. Audio transcription accepts common audio MIME types up to 20 MB. Generated image responses are bounded and validated. These endpoints forward user media to the configured third-party service; review its retention/privacy terms.

### Current implementation

- Image conversion (PNG/JPEG/WebP) and GIF assembly are implemented locally.
- OpenAI-compatible image generation is implemented, but requires the three IMAGE variables above.
- OpenAI-compatible speech-to-text and text-to-speech are implemented, but require the AUDIO variables and respective model IDs.
- Video generation is not implemented. It remains clearly marked unavailable; FFmpeg alone would only provide media processing, not generative video.
