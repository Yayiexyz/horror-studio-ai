from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import base64, json, os, re, time, urllib.parse, urllib.request, urllib.error, uuid

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="Horror Studio AI", version="0.3.0")
app.mount("/assets", StaticFiles(directory=ROOT / "frontend"), name="assets")

class CreateRequest(BaseModel):
    idea: str = Field(min_length=8, max_length=1000)
    language: str = "English"
    tone: str = "Psychological horror"
    protagonist: str = "A lone traveler"

class ImageRequest(BaseModel):
    prompt: str = Field(min_length=10, max_length=3000)

def comfy_url(path: str) -> str:
    base = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
    return base + path

def http_json(url: str, payload=None, timeout=20):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type":"application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def make_comfy_workflow(prompt: str):
    checkpoint = os.getenv("COMFYUI_CHECKPOINT", "v1-5-pruned-emaonly.safetensors")
    negative = "blurry, low quality, text, watermark, logo, extra limbs, deformed hands"
    seed = int.from_bytes(os.urandom(4), "big")
    return {
        "1": {"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":checkpoint}},
        "2": {"class_type":"CLIPTextEncode","inputs":{"text":prompt,"clip":["1",1]}},
        "3": {"class_type":"CLIPTextEncode","inputs":{"text":negative,"clip":["1",1]}},
        "4": {"class_type":"EmptyLatentImage","inputs":{"width":512,"height":896,"batch_size":1}},
        "5": {"class_type":"KSampler","inputs":{"seed":seed,"steps":22,"cfg":7,"sampler_name":"euler","scheduler":"normal","denoise":1,"model":["1",0],"positive":["2",0],"negative":["3",0],"latent_image":["4",0]}},
        "6": {"class_type":"VAEDecode","inputs":{"samples":["5",0],"vae":["1",2]}},
        "7": {"class_type":"SaveImage","inputs":{"filename_prefix":"horror_studio/scene","images":["6",0]}}
    }

@app.get("/")
def home():
    return FileResponse(ROOT / "frontend" / "index.html")

@app.get("/api/health")
def health():
    base = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
    try:
        http_json(base + "/system_stats", timeout=3)
        connected = True
        detail = "ComfyUI reachable"
    except Exception:
        connected = False
        detail = "ComfyUI not reachable from the app server"
    return {"status":"ok","app":"Horror Studio AI","mode":"open-source-comfyui","comfyui_connected":connected,"comfyui_detail":detail,"checkpoint":os.getenv("COMFYUI_CHECKPOINT","v1-5-pruned-emaonly.safetensors")}

@app.post("/api/storyboard")
def storyboard(req: CreateRequest):
    idea = re.sub(r"\s+", " ", req.idea).strip()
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
        if req.language.lower().startswith("tag"):
            narration = f"{beat} Sundan ang kuwento ni {req.protagonist.lower()} habang unti-unting nabubunyag ang hiwaga: {idea}."
        scenes.append({"scene":i,"start":(i-1)*4,"duration":4,"title":title,"narration":narration,"visual_prompt":visual,"camera":camera,"sound_effects":sfx})
    return {"title":idea[:72],"duration_seconds":60,"scene_count":15,"aspect_ratio":"9:16","resolution":"1080x1920","language":req.language,"tone":req.tone,"status":"storyboard_only","notice":"Storyboard is template-generated. Image generation uses your own ComfyUI instance and local model files; no paid inference API is used.","scenes":scenes}

@app.post("/api/generate-image")
def generate_image(req: ImageRequest):
    try:
        queued = http_json(comfy_url("/prompt"), {"prompt":make_comfy_workflow(req.prompt),"client_id":str(uuid.uuid4())}, timeout=30)
        prompt_id = queued.get("prompt_id")
        if not prompt_id:
            raise HTTPException(status_code=502, detail=f"ComfyUI did not accept the workflow: {queued}")
        deadline = time.time() + int(os.getenv("COMFYUI_TIMEOUT_SECONDS","240"))
        history = None
        while time.time() < deadline:
            time.sleep(2)
            try:
                history = http_json(comfy_url("/history/" + urllib.parse.quote(prompt_id)), timeout=15).get(prompt_id)
            except Exception:
                history = None
            if history and history.get("outputs"):
                break
            if history and history.get("status",{}).get("status_str") == "error":
                raise HTTPException(status_code=502, detail="ComfyUI workflow failed. Check the ComfyUI console for node/model errors.")
        if not history or not history.get("outputs"):
            raise HTTPException(status_code=504, detail="Image generation timed out. Check the ComfyUI queue and server.")
        for node_output in history["outputs"].values():
            for item in node_output.get("images",[]):
                params = urllib.parse.urlencode({"filename":item["filename"],"subfolder":item.get("subfolder",""),"type":item.get("type","output")})
                with urllib.request.urlopen(comfy_url("/view?"+params), timeout=30) as response:
                    encoded = base64.b64encode(response.read()).decode("ascii")
                return {"image_data_url":"data:image/png;base64,"+encoded,"model":os.getenv("COMFYUI_CHECKPOINT","v1-5-pruned-emaonly.safetensors"),"engine":"ComfyUI"}
        raise HTTPException(status_code=502, detail="ComfyUI finished but returned no image. Check the SaveImage node.")
    except HTTPException:
        raise
    except urllib.error.URLError as exc:
        raise HTTPException(status_code=503, detail=f"Cannot connect to ComfyUI at {os.getenv('COMFYUI_URL','http://127.0.0.1:8188')}. The ComfyUI server must be running and reachable from this backend.")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"ComfyUI image generation failed: {str(exc)[:400]}")

@app.post("/api/export")
def export_storyboard(payload: dict):
    from fastapi.responses import JSONResponse
    return JSONResponse(payload, headers={"Content-Disposition":"attachment; filename=horror-studio-storyboard.json"})
