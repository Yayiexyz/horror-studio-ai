# Horror Studio AI — Open Source Browser MVP

A browser-first, self-hostable starter for planning 60-second vertical horror videos.

## What works in this MVP
- Browser dashboard with project prompt and 15-scene storyboard.
- Deterministic scene-plan generation (clearly labelled as a starter engine, not an LLM).
- Per-scene narration, visual prompts, camera direction and SFX cues.
- Export storyboard JSON.
- FastAPI backend and Docker deployment scaffold.

## What is not enabled yet
- No actual image/video model is bundled or called.
- No hosted voice/SFX generation is configured.
- MP4 rendering is a next integration step; this MVP does not claim to render videos.
- A public browser URL requires deploying this source to a host. Free hosting does not imply free GPU inference.

## Run locally for development
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
Open `http://localhost:8000`. For a public deployment, use the included Dockerfile on a compatible container host and configure persistent storage if adding job history.

## Open-source stack
- Python + FastAPI (MIT)
- Vanilla HTML/CSS/JavaScript frontend
- Optional future integrations: ComfyUI / SDXL or another locally hosted image model, Piper TTS, FFmpeg.

Review model and voice licenses separately before commercial use. Keep secrets server-side; never place API keys in frontend JavaScript.


## Optional AI image generation (Hugging Face)

The Studio can generate a single storyboard scene image at a time through Hugging Face Inference Providers.

1. Create a Hugging Face User Access Token with **Inference Providers** permission at https://huggingface.co/settings/tokens.
2. In Render, open the `horror-studio-ai` web service → **Environment**.
3. Add `HF_TOKEN` with the token as its value. Never put this token in frontend code or commit it to GitHub.
4. Optionally set `HF_IMAGE_MODEL`; the default is `black-forest-labs/FLUX.1-dev`.
5. Save changes and redeploy. Generate only one scene image at a time from the storyboard.

**Cost note:** Hugging Face's current pricing page says Free users have no included monthly Inference Providers credits; credits must be purchased to use paid routed inference. Check current pricing and usage before adding credits. A token alone does not guarantee free generation.
