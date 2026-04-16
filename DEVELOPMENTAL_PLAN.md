# 🎬 The Pitch Visualizer — Developmental Architecture & Implementation Plan

> **Challenge 2: From Words to Storyboard**
> Darwix Technologies · Hackathon Submission

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Vision & Problem Statement](#2-vision--problem-statement)
3. [Technical Stack Selection (Local & Free)](#3-technical-stack-selection-local--free)
4. [System Architecture Overview](#4-system-architecture-overview)
5. [Architectural Deep Dive — Subsystem Integration](#5-architectural-deep-dive--subsystem-integration)
6. [Project Structure](#6-project-structure)
7. [Prompt Engineering Methodology](#7-prompt-engineering-methodology)
8. [Bonus Objectives Strategy](#8-bonus-objectives-strategy)
9. [Phase-by-Phase Development Master Plan](#9-phase-by-phase-development-master-plan)
10. [API Specification](#10-api-specification)
11. [Risk Analysis & Mitigation](#11-risk-analysis--mitigation)
12. [Verification & Testing Plan](#12-verification--testing-plan)
13. [Deliverables Checklist](#13-deliverables-checklist)

---

## 1. Executive Summary

This document outlines a comprehensive, phase-by-phase developmental architecture for **The Pitch Visualizer** — a service that ingests a block of narrative text, deconstructs it into key moments (scenes), and programmatically generates a multi-panel visual storyboard. The system is designed to run **entirely locally** with **zero cost**, leveraging open-source AI models for both prompt refinement and image generation.

### Key Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Language | Python 3.10+ | Ecosystem dominance in ML/AI tooling |
| Text Segmentation | spaCy (`en_core_web_sm`) | Linguistically aware, handles abbreviations |
| LLM Prompt Refinement | Ollama (local LLM) | Zero-cost, private, low-latency |
| Image Generation | Stable Diffusion v1.5 via `diffusers` | Runs on 8 GB VRAM (float16), excellent prompt adherence |
| Web Framework | FastAPI + Jinja2 | Async capable, modern, fast, built-in form handling |
| Styling | Vanilla CSS (modern glassmorphism) | No build step, premium feel |

---

## 2. Vision & Problem Statement

### The Problem

A powerful narrative is the cornerstone of any effective sales pitch. Storytelling transforms abstract features into tangible benefits. However, translating a well-crafted narrative into a compelling visual aid — like a storyboard or a slide deck — is a **significant creative and logistical bottleneck**. It requires manual effort, design skills, and time that sales teams rarely have.

### The Solution

**The Pitch Visualizer** automates this creative process. A user pastes a customer success story (or any narrative text), and the system:

1. **Segments** the text into logical scenes using NLP.
2. **Enhances** each scene into a visually descriptive prompt using a local LLM.
3. **Generates** a unique image for each scene using Stable Diffusion.
4. **Presents** the result as a cohesive, styled storyboard in the browser.

### Core Requirements Coverage

| # | Requirement | Implementation |
|---|---|---|
| 1 | Text Input | `<textarea>` on the FastAPI web form |
| 2 | Narrative Segmentation | spaCy sentence boundary detection (≥3 scenes) |
| 3 | Intelligent Prompt Engineering | Ollama LLM rewrites each sentence into a visual prompt |
| 4 | Image Generation | Stable Diffusion v1.5 via HuggingFace `diffusers` |
| 5 | Storyboard Presentation | FastAPI + Jinja2 HTML page with captioned panels |

---

## 3. Technical Stack Selection (Local & Free)

All components run locally with **zero API costs**.

### Dependencies

```
# Core
fastapi==0.115.*
uvicorn[standard]==0.34.*
jinja2==3.1.*
python-multipart==0.0.*

# NLP
spacy==3.8.*

# LLM (Ollama Python client)
ollama==0.4.*

# Image Generation
diffusers==0.32.*
transformers==4.48.*
accelerate==1.3.*
torch==2.6.*          # with CUDA support

# Utilities
Pillow==11.*
uuid              # stdlib
```

### External Services (Local)

| Service | Purpose | Install |
|---|---|---|
| **Ollama** | Local LLM inference | `winget install Ollama.Ollama` or https://ollama.com/download |
| **CUDA Toolkit** | GPU acceleration for Stable Diffusion | https://developer.nvidia.com/cuda-downloads |

### Hardware Requirements

| Component | Minimum | Recommended |
|---|---|---|
| GPU VRAM | 6 GB | 8+ GB (NVIDIA) |
| RAM | 8 GB | 16 GB |
| Disk | 10 GB free | 20 GB free (model weights) |
| CPU | 4 cores | 8 cores |

> **Note:** CPU-only inference is possible but will be significantly slower (5–10 min/image vs 10–30 sec/image on GPU).

---

## 4. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER / BROWSER                          │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │  index.html                                              │  │
│   │  ┌────────────────────┐  ┌──────────────────────────┐   │  │
│   │  │  <textarea>        │  │  Style Dropdown          │   │  │
│   │  │  Paste narrative   │  │  [Cinematic ▾]           │   │  │
│   │  └────────────────────┘  └──────────────────────────┘   │  │
│   │              [ ▶ Generate Storyboard ]                   │  │
│   └──────────────────────────────────────────────────────────┘  │
│                              │ POST /generate                   │
│                              ▼                                  │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │  storyboard.html                                         │  │
│   │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │  │
│   │  │ Panel 1 │  │ Panel 2 │  │ Panel 3 │  │ Panel N │   │  │
│   │  │ [Image] │  │ [Image] │  │ [Image] │  │ [Image] │   │  │
│   │  │ Caption │  │ Caption │  │ Caption │  │ Caption │   │  │
│   │  └─────────┘  └─────────┘  └─────────┘  └─────────┘   │  │
│   └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘

                    BACKEND (FastAPI + Python)
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  ┌───────────┐    ┌──────────────┐    ┌───────────────────┐    │
│  │ Segment   │───▶│ Prompt       │───▶│ Image             │    │
│  │ Engine    │    │ Refiner      │    │ Generator         │    │
│  │ (spaCy)   │    │ (Ollama LLM) │    │ (Stable Diffusion)│    │
│  └───────────┘    └──────────────┘    └───────────────────┘    │
│       │                  │                      │               │
│       ▼                  ▼                      ▼               │
│  List[str]         List[str]           List[PIL.Image]          │
│  (sentences)       (enhanced prompts)  (generated images)       │
│                                              │                  │
│                                              ▼                  │
│                                     static/images/*.png         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
raw_text ──▶ spaCy ──▶ sentences[] ──▶ Ollama LLM ──▶ enhanced_prompts[]
                                                              │
                                                              ▼
                                                    Stable Diffusion
                                                              │
                                                              ▼
                                                    image_paths[] + sentences[]
                                                              │
                                                              ▼
                                                    Jinja2 HTML Template
                                                              │
                                                              ▼
                                                    Browser (Storyboard)
```

---

## 5. Architectural Deep Dive — Subsystem Integration

### 5.1 The Segmentation Engine (spaCy)

**Purpose:** Break narrative text into logical scenes.

**Why spaCy over `str.split('.')`?**

| Approach | `"Dr. Smith went to the U.K."` | Verdict |
|---|---|---|
| `text.split('.')` | `["Dr", " Smith went to the U", "K", ""]` | ❌ Broken |
| spaCy `doc.sents` | `["Dr. Smith went to the U.K."]` | ✅ Correct |

**Implementation:**

```python
import spacy

nlp = spacy.load("en_core_web_sm")

def segment_text(text: str) -> list[str]:
    """Split narrative text into logical sentences using spaCy."""
    doc = nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]
    return sentences
```

**Edge Cases Handled:**
- Abbreviations (Dr., U.K., Corp.)
- Multiple punctuation marks (!! or ?!)
- Quotes and dialogue
- Empty segments filtered out

---

### 5.2 Intelligent Prompt Refinement (Ollama Local LLM)

**Purpose:** Transform raw sentences into visually descriptive image generation prompts.

**Why Not Use Raw Sentences?**

| Input | Raw Sentence as Prompt | Enhanced Prompt |
|---|---|---|
| *"The customer was happy."* | Generic clipart-style image | *"A joyous business professional smiling brightly in a sunlit modern office, warm golden hour lighting, highly detailed, photorealistic, depth of field, 8K"* |

**Ollama System Prompt Design:**

```
You are an expert AI image prompt engineer specializing in Stable Diffusion.

Given a sentence from a narrative, transform it into a highly detailed,
visually descriptive image generation prompt.

Rules:
1. Describe the SCENE visually — subjects, environment, lighting, mood.
2. Include artistic style keywords (e.g., "photorealistic", "cinematic lighting").
3. Add quality boosters: "highly detailed, 8K, sharp focus, professional".
4. Keep the prompt under 75 tokens (CLIP limit for SD 1.5).
5. Do NOT include any explanation — return ONLY the prompt text.
6. Append the following style modifier: {user_selected_style}

Output format: Return ONLY the enhanced prompt, nothing else.
```

**Implementation:**

```python
import ollama

SYSTEM_PROMPT = """You are an expert AI image prompt engineer..."""  # as above

def enhance_prompt(sentence: str, style: str = "cinematic") -> str:
    """Use local Ollama LLM to enhance a sentence into an SD prompt."""
    response = ollama.chat(
        model="llama3",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.replace("{user_selected_style}", style)},
            {"role": "user", "content": sentence}
        ]
    )
    return response["message"]["content"].strip()
```

**Recommended Ollama Models (ranked by speed):**

| Model | Size | Speed | Quality |
|---|---|---|---|
| `qwen2.5:3b` | ~2 GB | ⚡⚡⚡ Fastest | Good |
| `llama3:8b` | ~4.7 GB | ⚡⚡ Fast | Very Good |
| `mistral:7b` | ~4.1 GB | ⚡⚡ Fast | Very Good |
| `llama3:70b` | ~40 GB | ⚡ Slow | Excellent |

> **Recommendation:** Use `llama3:8b` for the best balance of quality and speed on consumer hardware.

---

### 5.3 Local Image Generation (Stable Diffusion)

**Purpose:** Generate unique images from enhanced prompts.

**Model Selection:** `stable-diffusion-v1-5/stable-diffusion-v1-5`

| Feature | Value |
|---|---|
| VRAM Usage (float16) | ~4 GB |
| Generation Time (512x512) | 10–30 sec/image (RTX 3060+) |
| Prompt Adherence | Excellent |
| License | CreativeML Open RAIL-M |

**Implementation:**

```python
import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
import uuid
import os

# Initialize pipeline (once at startup)
pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
    safety_checker=None       # disable NSFW filter for speed
)
pipe = pipe.to("cuda")       # or "cpu" for CPU-only
pipe.enable_attention_slicing()  # reduce VRAM usage

def generate_image(prompt: str, output_dir: str = "static/images") -> str:
    """Generate an image from a prompt and save to disk."""
    os.makedirs(output_dir, exist_ok=True)
    
    image = pipe(
        prompt,
        num_inference_steps=30,
        guidance_scale=7.5,
        width=512,
        height=512
    ).images[0]
    
    filename = f"{uuid.uuid4().hex}.png"
    filepath = os.path.join(output_dir, filename)
    image.save(filepath)
    
    return filename
```

**Optimization Techniques:**

- **`torch.float16`** — halves VRAM usage and doubles speed.
- **`enable_attention_slicing()`** — further reduces peak VRAM by ~20%.
- **`safety_checker=None`** — removes the NSFW classifier to save ~1 GB VRAM and ~2 sec/image.
- **Negative Prompts** — Use to avoid common artifacts: `"blurry, low quality, deformed, watermark, text, signature"`.

---

### 5.4 Dynamic Web Presentation (FastAPI + Jinja2)

**Purpose:** Serve the user interface and render the storyboard.

**Implementation:**

```python
from fastapi import FastAPI, Form, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

app = FastAPI(title="The Pitch Visualizer")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate", response_class=HTMLResponse)
async def generate(request: Request, narrative: str = Form(...), style: str = Form("cinematic")):
    # 1. Segment
    sentences = segment_text(narrative)
    
    # 2. Enhance + Generate
    panels = []
    for sentence in sentences:
        enhanced = enhance_prompt(sentence, style)
        image_file = generate_image(enhanced)
        panels.append({
            "sentence": sentence,
            "prompt": enhanced,
            "image": f"/static/images/{image_file}"
        })
    
    # 3. Render storyboard
    return templates.TemplateResponse("storyboard.html", {
        "request": request,
        "panels": panels,
        "style": style
    })
```

---

## 6. Project Structure

```
DARWIX CHALLENGE/
├── DEVELOPMENTAL_PLAN.md          # This document
├── README.md                      # Project overview & setup guide
├── requirements.txt               # Python dependencies
├── main.py                        # FastAPI application entry point
├── text_processor.py              # spaCy segmentation + Ollama prompt refinement
├── image_generator.py             # Stable Diffusion pipeline wrapper
├── static/
│   ├── css/
│   │   └── style.css              # Main stylesheet (glassmorphism, modern UI)
│   ├── js/
│   │   └── app.js                 # Client-side interactivity (loading states)
│   └── images/                    # Generated storyboard images (runtime)
│       └── .gitkeep
└── templates/
    ├── base.html                  # Base template (head, fonts, layout)
    ├── index.html                 # Home page — text input form
    └── storyboard.html            # Generated storyboard display
```

---

## 7. Prompt Engineering Methodology

### The Three-Layer Enhancement Pipeline

```
Layer 1: Raw Sentence (from user input)
    "Our client saw a 200% increase in sales after adopting the platform."

        │ spaCy validates sentence boundaries
        ▼

Layer 2: LLM-Enhanced Prompt (Ollama)
    "A triumphant business executive reviewing soaring sales charts on a
    sleek glass monitor, modern office with city skyline view, warm golden
    hour lighting streaming through floor-to-ceiling windows, cinematic
    composition, highly detailed, photorealistic, 8K"

        │ Style modifier appended
        ▼

Layer 3: Final Generation Prompt (with negative prompt)
    POSITIVE: [Layer 2 output]
    NEGATIVE: "blurry, low quality, deformed, watermark, text, signature,
              bad anatomy, extra limbs, cropped, worst quality"
```

### Why This Approach Works

1. **Semantic Understanding:** The LLM understands the *meaning* of the sentence and translates abstract concepts ("200% increase in sales") into *visual* representations (soaring charts, triumphant expressions).
2. **Style Injection:** A consistent style modifier is appended to every prompt, ensuring visual coherence across panels.
3. **Quality Control:** Negative prompts act as guardrails to avoid common SD artifacts.
4. **Token Efficiency:** The LLM is instructed to keep prompts under 75 tokens (the CLIP encoder's effective limit for SD 1.5), ensuring maximum prompt adherence.

---

## 8. Bonus Objectives Strategy

### ✅ LLM-Powered Prompt Refinement
**Status:** Core feature — powered by local Ollama.

### ✅ Visual Consistency
**Approach:** Every enhanced prompt receives a **global style suffix** based on the user's selection.

| Style Selection | Appended Keywords |
|---|---|
| Cinematic | `cinematic lighting, dramatic composition, film grain, anamorphic` |
| Photorealistic | `photorealistic, highly detailed, 8K, DSLR photo, depth of field` |
| Watercolor | `watercolor painting, soft washes, paper texture, artistic, delicate` |
| Cyberpunk | `cyberpunk aesthetic, neon lights, rain-soaked streets, futuristic, dark` |
| Comic Book | `comic book art, bold outlines, halftone dots, vibrant colors, dynamic` |
| Studio Ghibli | `Studio Ghibli style, anime, lush scenery, whimsical, hand-drawn feel` |

### ✅ User-Selectable Styles
**Approach:** A `<select>` dropdown on `index.html` sends the chosen style as a form field to the backend.

### ✅ Dynamic UI
**Features:**
- Loading spinner with progress text during generation.
- Panel-by-panel reveal animation on the storyboard page.
- Responsive CSS grid layout for storyboard panels.
- Glassmorphism design for a premium, modern aesthetic.

---

## 9. Phase-by-Phase Development Master Plan

### Phase 1: Environment Provisioning (Minutes 0 – 30)

- [ ] Create Python virtual environment
- [ ] Install all Python dependencies via `requirements.txt`
- [ ] Download spaCy language model: `python -m spacy download en_core_web_sm`
- [ ] Install Ollama and pull LLM model: `ollama pull llama3`
- [ ] Verify GPU/CUDA availability for Stable Diffusion
- [ ] Create project directory structure

**Validation Gate:** `python -c "import spacy, ollama, diffusers; print('OK')"` succeeds.

---

### Phase 2: Segmentation & Prompt Logic (Minutes 30 – 60)

- [ ] Create `text_processor.py`
- [ ] Implement `segment_text(text: str) -> list[str]` using spaCy
- [ ] Implement `enhance_prompt(sentence: str, style: str) -> str` using Ollama
- [ ] Design and test the Ollama system prompt
- [ ] Write unit tests for edge cases (abbreviations, short text, empty input)

**Validation Gate:** Running the module standalone with a sample paragraph produces ≥3 enhanced prompts.

---

### Phase 3: The Image Pipeline (Minutes 60 – 120)

- [ ] Create `image_generator.py`
- [ ] Implement `initialize_pipeline()` — loads SD 1.5 with float16 + CUDA
- [ ] Implement `generate_image(prompt: str) -> str` — generates and saves image
- [ ] Implement `generate_storyboard(prompts: list[str]) -> list[str]` — batch loop
- [ ] Add negative prompt support
- [ ] Test with 3 sample prompts to verify image quality

**Validation Gate:** Three `.png` files appear in `static/images/` with reasonable visual quality.

---

### Phase 4: API & Template Integration (Minutes 120 – 180)

- [ ] Create `main.py` with FastAPI app
- [ ] Set up Jinja2Templates and static file mounting
- [ ] Implement `GET /` route (home page)
- [ ] Implement `POST /generate` route (process → render storyboard)
- [ ] Create `templates/base.html` (shared layout, fonts, head)
- [ ] Create `templates/index.html` (textarea + style dropdown + submit)
- [ ] Create `templates/storyboard.html` (panel grid with images + captions)

**Validation Gate:** Full roundtrip works — submit text → see storyboard with generated images.

---

### Phase 5: UI Polish & Bonus Features (Minutes 180 – 240)

- [ ] Design and implement premium CSS (glassmorphism, gradients, animations)
- [ ] Add loading state with spinner and progress messages (vanilla JS)
- [ ] Implement panel-by-panel reveal animation
- [ ] Style the storyboard for responsive layouts (mobile + desktop)
- [ ] Add style dropdown with 6 preset artistic styles
- [ ] Final end-to-end testing with multiple narrative inputs

**Validation Gate:** Complete, visually polished application that handles diverse narrative inputs.

---

## 10. API Specification

### Endpoints

| Method | Path | Description | Content Type |
|---|---|---|---|
| `GET` | `/` | Home page with input form | `text/html` |
| `POST` | `/generate` | Process text → generate storyboard | `multipart/form-data` |
| `GET` | `/static/{path}` | Serve static assets (CSS, JS, images) | varies |

### `POST /generate` — Form Fields

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `narrative` | `string` | ✅ Yes | — | The narrative text (3–5 sentences recommended) |
| `style` | `string` | ❌ No | `"cinematic"` | Visual style preset |

### Response

Returns an HTML page (`storyboard.html`) rendered with:

```json
{
  "panels": [
    {
      "sentence": "Original sentence from the narrative.",
      "prompt": "LLM-enhanced visual prompt used for generation.",
      "image": "/static/images/<uuid>.png"
    }
  ],
  "style": "cinematic"
}
```

---

## 11. Risk Analysis & Mitigation

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| **Insufficient GPU VRAM** | Cannot generate images | Medium | Use `enable_attention_slicing()`, reduce to 384×384, or fall back to CPU |
| **Ollama model not responding** | No prompt enhancement | Low | Implement fallback: use basic keyword injection without LLM |
| **Stable Diffusion model download slow** | Delays Phase 3 | Medium | Pre-download model weights, cache in HuggingFace default directory |
| **spaCy produces too few segments** | < 3 panels | Low | Add rule: if < 3 sentences, split on clauses (commas, semicolons) |
| **NSFW content in generated images** | Inappropriate output | Low | Re-enable safety checker for production; use negative prompts |
| **Generation takes too long** | Poor UX | Medium | Reduce inference steps to 20, add progress feedback to UI |
| **Ollama returns verbose output** | Bad prompt quality | Medium | Strict system prompt + post-processing to extract only the prompt |

### Fallback Strategies

```
Primary Path:   spaCy → Ollama LLM → Stable Diffusion → FastAPI
Fallback 1:     spaCy → Basic keyword injection → Stable Diffusion → FastAPI
Fallback 2:     str.split('.') → Basic keyword injection → Placeholder images → FastAPI
```

---

## 12. Verification & Testing Plan

### Automated Tests

```bash
# Unit tests for text processing
python -m pytest tests/test_text_processor.py -v

# Unit tests for image generation (mock pipeline)
python -m pytest tests/test_image_generator.py -v

# Integration test — full pipeline
python -m pytest tests/test_integration.py -v
```

### Manual Test Cases

| # | Test Case | Input | Expected Result |
|---|---|---|---|
| 1 | Standard narrative | 4-sentence customer success story | 4 panels with relevant images |
| 2 | Short input | "The product was amazing." | 1 panel (or 3 panels if clause-split) |
| 3 | Long input | 10-sentence essay | 10 panels, all generated correctly |
| 4 | Abbreviations | "Dr. Smith at Corp. Inc. loved it." | 1 sentence, not split at abbreviations |
| 5 | Style selection | Same text, "cinematic" vs "watercolor" | Visually distinct storyboards |
| 6 | Empty input | `""` | Error message, no crash |

### Browser Verification

1. Navigate to `http://localhost:8000`
2. Verify form renders with textarea and style dropdown
3. Paste sample narrative and submit
4. Verify loading state appears
5. Verify storyboard renders with correct number of panels
6. Verify images are visually relevant to the text
7. Verify captions match original sentences
8. Test responsive layout at mobile and desktop widths

---

## 13. Deliverables Checklist

### Repository Contents

- [ ] `README.md` — Project description, setup instructions, design notes
- [ ] `DEVELOPMENTAL_PLAN.md` — This document
- [ ] `requirements.txt` — Pinned Python dependencies
- [ ] `main.py` — FastAPI application
- [ ] `text_processor.py` — spaCy segmentation + Ollama prompt refinement
- [ ] `image_generator.py` — Stable Diffusion pipeline wrapper
- [ ] `templates/` — Jinja2 HTML templates
- [ ] `static/css/style.css` — Premium UI stylesheet
- [ ] `static/js/app.js` — Client-side interactivity
- [ ] `static/images/.gitkeep` — Placeholder for generated images

### README Requirements

- [ ] Project description and capabilities
- [ ] Setup instructions (virtual env, dependencies, Ollama, CUDA)
- [ ] API key management notes (N/A — fully local stack)
- [ ] Design choices documentation
- [ ] Prompt engineering methodology explanation
- [ ] Screenshot(s) of the running application

---

## Appendix A: Sample Input/Output

### Input Narrative

> "Acme Corp was struggling with declining customer engagement. Their sales team spent
> hours creating personalized pitch decks manually. After adopting our AI-powered platform,
> they automated their entire content creation workflow. Within three months, Acme Corp
> saw a 200% increase in customer engagement and cut pitch preparation time by 80%."

### Segmented Scenes

1. *"Acme Corp was struggling with declining customer engagement."*
2. *"Their sales team spent hours creating personalized pitch decks manually."*
3. *"After adopting our AI-powered platform, they automated their entire content creation workflow."*
4. *"Within three months, Acme Corp saw a 200% increase in customer engagement and cut pitch preparation time by 80%."*

### Enhanced Prompts (Cinematic Style)

1. *"A dimly lit corporate boardroom, frustrated executives reviewing declining charts on a large screen, moody blue tones, dramatic shadows, cinematic lighting, highly detailed, 8K"*
2. *"An overwhelmed sales professional surrounded by stacks of presentation slides and papers, late night office, warm desk lamp, cinematic composition, photorealistic, detailed"*
3. *"A futuristic holographic AI interface illuminating a modern workspace, team members watching in awe, blue and white glow, cinematic lighting, sci-fi inspired, highly detailed"*
4. *"A triumphant business team celebrating around soaring green growth charts on a sleek display, confetti, bright warm lighting, cinematic victory moment, photorealistic, 8K"*

---

## Appendix B: Quick-Start Commands

```bash
# 1. Clone and setup
cd "DARWIX CHALLENGE"
python -m venv venv
.\venv\Scripts\activate           # Windows
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 2. Start Ollama (in separate terminal)
ollama serve
ollama pull llama3

# 3. Run the application
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 4. Open browser
# Navigate to http://localhost:8000
```

---

*Document prepared for Darwix Technologies Hackathon — Challenge 2*
*Last updated: 2026-04-16*
