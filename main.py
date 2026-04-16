"""
main.py - The Pitch Visualizer (FastAPI Application)

Entry point for the web application. Orchestrates the full pipeline:
  Text -> spaCy Segmentation -> LLM Prompt Enhancement -> Stable Diffusion -> Storyboard
"""

import os
import time

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from image_generator import generate_image
from text_processor import (
    DEFAULT_STYLE,
    STYLE_PRESETS,
    enhance_prompt,
    get_prompt_engine_status,
    segment_text,
)

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="The Pitch Visualizer",
    description="Transform narrative text into visual storyboards using AI",
    version="1.0.0",
)

os.makedirs("static/images", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the home page with the input form."""
    prompt_engine = get_prompt_engine_status()
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "styles": STYLE_PRESETS,
            "default_style": DEFAULT_STYLE,
            "prompt_engine": prompt_engine,
        },
    )


@app.post("/generate", response_class=HTMLResponse)
async def generate_storyboard(
    request: Request,
    narrative: str = Form(...),
    style: str = Form(DEFAULT_STYLE),
):
    """
    Process the narrative text and generate a visual storyboard.

    Pipeline: Text -> Segment -> Enhance prompts -> Generate images -> Render
    """
    start_time = time.time()
    prompt_engine = get_prompt_engine_status()

    narrative = narrative.strip()
    if not narrative:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "styles": STYLE_PRESETS,
                "default_style": style,
                "error": "Please enter some narrative text to visualize.",
                "prompt_engine": prompt_engine,
            },
        )

    if style not in STYLE_PRESETS:
        style = DEFAULT_STYLE

    sentences = segment_text(narrative)
    if not sentences:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "styles": STYLE_PRESETS,
                "default_style": style,
                "error": "Could not extract any scenes from the text. Please try a longer narrative.",
                "prompt_engine": prompt_engine,
            },
        )

    panels = []
    for i, sentence in enumerate(sentences, 1):
        print(f"[Pipeline] Processing panel {i}/{len(sentences)}: {sentence[:60]}...")

        enhanced_prompt = enhance_prompt(sentence, style)
        image_filename = generate_image(enhanced_prompt)

        panels.append(
            {
                "number": i,
                "sentence": sentence,
                "prompt": enhanced_prompt,
                "image": f"/static/images/{image_filename}",
            }
        )

    elapsed = round(time.time() - start_time, 1)

    return templates.TemplateResponse(
        request,
        "storyboard.html",
        {
            "panels": panels,
            "style": style,
            "style_name": style.replace("_", " ").title(),
            "total_panels": len(panels),
            "elapsed_time": elapsed,
            "narrative": narrative,
            "prompt_engine": prompt_engine,
        },
    )


@app.get("/api/styles", response_class=JSONResponse)
async def get_styles():
    """Return available style presets."""
    return {
        "styles": list(STYLE_PRESETS.keys()),
        "default": DEFAULT_STYLE,
    }


# Run with: uvicorn main:app --reload --host 0.0.0.0 --port 8000
