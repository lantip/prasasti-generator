from fastapi import FastAPI, Request, Form, Response, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from helper.engine import PrasastiMaker
from pathlib import Path
import io
import os
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent

FONT_MAP = {
    "bali": BASE_DIR / "static/font/bali__Patra_Bali.ttf",
    "batak": BASE_DIR / "static/font/batak__Batak-Unicode-Regular_Final.ttf",
    "jawa": BASE_DIR / "static/font/jawa__nyk_Ngayogyan_Jejeg.ttf",
    "kawi": BASE_DIR / "static/font/kawi_AP_Kawi_Roman.ttf",
    "lontara": BASE_DIR / "static/font/lontara__kuruxsumaqfx.ttf",
    "pegon": BASE_DIR / "static/notofont/pegon__JAWI-Readex Pro-biasa.ttf",
    "rejang": BASE_DIR / "static/font/rejang__LXTanjungTanah.otf",
    "sunda": BASE_DIR / "static/notofont/NotoSansSundanese-Regular.ttf",
}

SCHEMES = sorted(FONT_MAP.keys())

TEMP_UPLOAD_DIR = BASE_DIR / "temp_uploads"
TEMP_UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Aksara Nusantara Prasasti Generator")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "schemes": SCHEMES,
        "default_text": "Coba tulis aksara Jawa",
        "default_scheme": "jawa"
    })


@app.post("/generate_prasasti")
async def generate_prasasti(
    text_input: str = Form(...),
    scheme_name: str = Form(...),
    font_size: int = Form(50),
    scale_factor: float = Form(1.0),
    align_mode: str = Form("center"),
    image_file_path: str = Form(None),
    combine_mode: str = Form("prasasti")
):
    if scheme_name not in FONT_MAP:
        raise HTTPException(status_code=400, detail=f"Unsupported script scheme: {scheme_name}")
    
    font_path = FONT_MAP[scheme_name]
    if not font_path.exists():
        raise HTTPException(status_code=500, detail=f"Font file not found: {font_path}")

    prasasti_maker = PrasastiMaker(
        font_path=str(font_path),
        font_size=font_size,
        border_color=(255, 255, 255, 255), 
        padding=40,
        bg_transparent=True,
        crop=True,
        text_align=align_mode
    )
    
    file_content = None
    content_type = None

    if image_file_path:
        local_image_path = BASE_DIR / image_file_path.lstrip('/')
    else:
        local_image_path = BASE_DIR / "static/stone/1.jpg"

    if not local_image_path.exists():
        raise HTTPException(status_code=404, detail="Background stone image not found")

    output_buffer = io.BytesIO()
    
    try:
        prasasti_maker.process_prasasti(
            image_path=local_image_path,
            input_text=text_input,
            scheme_name=scheme_name,
            mode=combine_mode,
            scale=scale_factor,
            output_path=output_buffer
        )
        output_buffer.seek(0)
        file_content = output_buffer.read()
        content_type = 'image/png'
        if file_content is None:
             raise HTTPException(status_code=500, detail="File content generation failed.")

        output_buffer = io.BytesIO(file_content)
        print(f"[SERVER END] Prasasti generation complete. Type: {content_type}")
        
    except Exception as e:
        print(f"Error during prasasti generation: {e}")
        raise HTTPException(status_code=500, detail=f"Prasasti generation failed: {e}")

    return StreamingResponse(output_buffer, media_type=content_type)