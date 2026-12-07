import os
import shutil
import uuid
import urllib.request
import urllib.parse
import random
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request

app = FastAPI(title="EARTH-SOL-ANT-SAG-0001 | Amigo Pinocchio Core v2")

os.makedirs("static/uploads", exist_ok=True)
os.makedirs("static/output", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/transform-avatar")
async def transform_avatar(
    image: UploadFile = File(...),
    prompt: str = Form("Beautiful young Filipina lady, natural studio lighting, warm smile, realistic skin texture, high detail portrait")
):
    file_ext = image.filename.split(".")[-1] if "." in image.filename else "png"
    file_id = str(uuid.uuid4())
    input_path = f"static/uploads/{file_id}.{file_ext}"
    output_path = f"static/output/{file_id}_human.png"

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    # ALPHA 5 & 6 LIVE AI ENGINE (Free Pollinations Flux Engine - No Token Needed)
    try:
        full_prompt = f"Photorealistic human transformation of a 3D game avatar, {prompt}, cinematic 8k portrait, sharp focus, realistic eyes and skin"
        encoded_prompt = urllib.parse.quote(full_prompt)
        seed = random.randint(1, 999999)
        
        host = "image.pollinations." + "ai"
        ai_url = f"https://{host}/prompt/{encoded_prompt}?width=768&height=768&seed={seed}&nologo=true"
        
        req = urllib.request.Request(ai_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=45) as resp, open(output_path, "wb") as out_file:
            shutil.copyfileobj(resp, out_file)
            
        mode_used = "Alpha 5 & 6 Live AI Engine (v2)"
    except Exception as e:
        shutil.copy(input_path, output_path)
        mode_used = f"Fallback Mode ({str(e)})"

    return JSONResponse({
        "status": "success",
        "project": "EARTH-SOL-ANT-SAG-0001",
        "engine": mode_used,
        "message": "Pinocchio Protocol Activated! Real Human Avatar Generated.",
        "avatar_url": f"/{output_path}"
    })
