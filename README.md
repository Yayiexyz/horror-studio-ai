# Horror Studio AI — Open-source self-hosted studio

A browser-first storyboard studio with optional local ComfyUI image generation.

## What works
- 15-scene / 60-second storyboard planner (template-based).
- English or Tagalog narration text.
- Scene visual prompts, camera notes and SFX cues.
- JSON export.
- One-image-at-a-time generation through the ComfyUI HTTP API.

## Truly free / no usage-meter API path
This project does not call Hugging Face Inference Providers, OpenAI, or another paid image API. It sends generation workflows to a ComfyUI server that you run and control. Model files and compute run on your own hardware. There is no per-image API bill, but electricity, hardware limits, model licenses, storage and your internet connection still apply. It is not unlimited in speed or capacity.

## Important hosting architecture
The web app is currently deployed on Render. Render's free web service is CPU-only for this use case and cannot access your laptop's `localhost`. To generate images from the hosted Render website, the backend needs a secure network route to your running ComfyUI server. Do not expose ComfyUI's port directly to the public internet. Use a private VPN/tunnel with access controls, or run the app backend and ComfyUI on the same trusted machine/network.

Set these Render/backend environment variables only after configuring a secure route:
- `COMFYUI_URL`: reachable ComfyUI base URL (default `http://127.0.0.1:8188`)
- `COMFYUI_CHECKPOINT`: exact checkpoint filename installed in ComfyUI (default `v1-5-pruned-emaonly.safetensors`)
- `COMFYUI_TIMEOUT_SECONDS`: optional generation timeout (default 240)

The default workflow uses a standard CheckpointLoaderSimple, CLIPTextEncode, EmptyLatentImage (512x896), KSampler, VAEDecode and SaveImage graph. It assumes a compatible SD 1.5 checkpoint. If your checkpoint is different, adjust the workflow before use.

## Run ComfyUI on Windows
Follow the official ComfyUI installation instructions: https://github.com/Comfy-Org/ComfyUI
The official project recommends Comfy Desktop for new users and also documents Windows portable builds. Install a model checkpoint separately and review its license and commercial-use terms. A smaller SD 1.5 checkpoint is a more realistic first test on a 6 GB VRAM GPU than large high-resolution models.

Start ComfyUI with its API enabled (default local server at `http://127.0.0.1:8188`). Keep it bound to localhost unless you know how to secure remote access.

## MP4, voice and audio
This version does not yet render MP4 or generate TTS/SFX. FFmpeg and open-source TTS can be integrated in a later stage. No unlimited free hosted GPU service is promised.

## Development
```bash
cd backend
python -m venv .venv
pip install -r requirements.txt
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000`.

Keep credentials and private tunnel tokens out of GitHub. Review each model's license before commercial use.
