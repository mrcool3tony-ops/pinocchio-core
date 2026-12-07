import os
import shutil
import uuid
import urllib.request
import replicate
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request

app = FastAPI(title="EARTH-SOL-ANT-SAG-0001 | Amigo Pinocchio Core")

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
    prompt: str = Form("Realistic human portrait, natural lighting, Pinoy look")
):
    file_ext = image.filename.split(".")[-1] if "." in image.filename else "png"
    file_id = str(uuid.uuid4())
    input_path = f"static/uploads/{file_id}.{file_ext}"
    output_path = f"static/output/{file_id}_human.png"

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    api_token = os.getenv("REPLICATE_API_TOKEN")
    
    if not api_token:
        shutil.copy(input_path, output_path)
        mode_used = "Simulation Fallback (Set REPLICATE_API_TOKEN for live AI)"
    else:
        try:
            with open(input_path, "rb") as img_file:
                output = replicate.run(
                    "black-forest-labs/flux-kontext-pro",
                    input={
                        "prompt": f"Transform this avatar/character into a {prompt}, photorealistic, detailed skin texture, 8k",
                        "input_image": img_file,
                        "output_format": "png"
                    }
                )
            result_url = output[0] if isinstance(output, list) else str(output)
            urllib.request.urlretrieve(result_url, output_path)
            mode_used = "Alpha 5 & 6 Live AI Engine (Replicate)"
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"AI Engine Error: {str(e)}")

    return JSONResponse({
        "status": "success",
        "project": "EARTH-SOL-ANT-SAG-0001",
        "engine": mode_used,
        "message": "Pinocchio Protocol Activated! Avatar transformed.",
        "avatar_url": f"/{output_path}"
    })
