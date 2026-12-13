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
