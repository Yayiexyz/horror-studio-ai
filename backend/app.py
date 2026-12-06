from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from huggingface_hub import InferenceClient
import base64, os, re
from io import BytesIO

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="Horror Studio AI", version="0.2.0")
app.mount("/assets", StaticFiles(directory=ROOT / "frontend"), name="assets")

class CreateRequest(BaseModel):
    idea: str = Field(min_length=8, max_length=1000)
    language: str = "English"
    tone: str = "Psychological horror"
    protagonist: str = "A lone traveler"

class ImageRequest(BaseModel):
    prompt: str = Field(min_length=10, max_length=3000)

@app.get("/")
def home():
    return FileResponse(ROOT / "frontend" / "index.html")

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": "Horror Studio AI",
        "mode": "storyboard-plus-optional-huggingface-image",
        "image_generation_configured": bool(os.getenv("HF_TOKEN")),
    }

@app.post("/api/storyboard")
def storyboard(req: CreateRequest):
    idea = re.sub(r"\\s+", " ", req.idea).strip()
    language = req.language
    beats = [
        ("The ordinary world", "Establish the location and protagonist. Introduce one detail that feels slightly wrong.", "Slow push-in", "Distant wind"),
        ("The first clue", "The protagonist notices an unexplained sound or object connected to the premise.", "Gentle pan right", "Soft room tone, faint creak"),
        ("A warning", "A message or local warning suggests the place should not be visited.", "Slow zoom", "Low ominous drone"),
        ("Crossing the threshold", "The protagonist enters the forbidden or abandoned location.", "Forward tracking", "Footsteps, door hinge"),
        ("Something moves", "A background shape appears for a moment, then disappears.", "Subtle handheld shake", "Short reversed swell"),
        ("False safety", "The protagonist finds a seemingly safe room and pauses to listen.", "Locked frame, slow zoom", "Near silence, breathing"),
        ("The second signal", "A familiar voice or repeated sound comes from somewhere impossible.", "Pan toward doorway", "Distant whisper-like texture"),
        ("The reveal begins", "A visual detail reveals that the protagonist has misunderstood the situation.", "Quick push-in", "Rising tension pulse"),
        ("The pursuit", "The protagonist tries to leave but the environment seems to change.", "Urgent tracking", "Fast footsteps, rising drone"),
        ("No way out", "The exit is blocked or leads back to the same place.", "Small orbit", "Impact, low rumble"),
        ("The presence", "The threat becomes clearly visible, but keep the framing atmospheric rather than graphic.", "Slow reveal from shadow", "Sharp sting, sustained drone"),
        ("The truth", "A clue connects the protagonist to the haunting or explains the repeated warning.", "Close-up push-in", "Drone drops to silence"),
        ("The last attempt", "The protagonist makes one desperate attempt to escape.", "Handheld shake", "Breath, quick steps"),
        ("The twist", "The apparent escape reveals that the danger followed them or was already with them.", "Sudden snap zoom", "Stinger, brief silence"),
        ("The final image", "End on one unsettling image and a short unresolved question.", "Very slow pull-back", "One final distant sound"),
    ]
    scenes=[]
    for i,(title,beat,camera,sfx) in enumerate(beats,1):
        narration = f"{beat} The story follows {req.protagonist.lower()} as the mystery of {idea.lower()} unfolds." if i in (1,4,8,12,15) else beat
        visual = f"Vertical 9:16 original 2D educational-cartoon horror illustration, clean bold black outlines, flat muted colors, subtle cel shading, cinematic lighting, consistent protagonist: {req.protagonist}. Scene: {beat} Story premise: {idea}. No text, no watermark."
        if language.lower().startswith("tag"):
            narration = f"{beat} Sundan ang kuwento ni {req.protagonist.lower()} habang unti-unting nabubunyag ang hiwaga: {idea}."
        scenes.append({"scene":i,"start":(i-1)*4,"duration":4,"title":title,"narration":narration,"visual_prompt":visual,"camera":camera,"sound_effects":sfx})
    return {"title":idea[:72],"duration_seconds":60,"scene_count":15,"aspect_ratio":"9:16","resolution":"1080x1920","language":language,"tone":req.tone,"status":"storyboard_only","notice":"Storyboard is template-generated. AI image generation is available when HF_TOKEN is configured; voice, sound and video rendering are not connected yet.","scenes":scenes}

@app.post("/api/generate-image")
def generate_image(req: ImageRequest):
    token = os.getenv("HF_TOKEN")
    if not token:
        raise HTTPException(status_code=503, detail="Hugging Face is not connected yet. Add HF_TOKEN in Render → Environment, then redeploy.")
    model = os.getenv("HF_IMAGE_MODEL", "black-forest-labs/FLUX.1-dev")
    try:
        client = InferenceClient(api_key=token)
        image = client.text_to_image(
            prompt=req.prompt,
            model=model,
            width=768,
            height=1360,
        )
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return {"image_data_url": "data:image/png;base64," + encoded, "model": model}
    except Exception as exc:
        message = str(exc)
        if len(message) > 500:
            message = message[:500]
        raise HTTPException(status_code=502, detail=f"Hugging Face image generation failed: {message}")

@app.post("/api/export")
def export_storyboard(payload: dict):
    from fastapi.responses import JSONResponse
    return JSONResponse(payload, headers={"Content-Disposition":"attachment; filename=horror-studio-storyboard.json"})
