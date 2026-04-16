# The Pitch Visualizer

Transform narrative text into a multi-panel visual storyboard using local AI tooling.

Built for the Darwix Technologies Hackathon, this project takes a short narrative, splits it into visual scenes, enhances each scene into an image prompt, and renders the results as a styled storyboard in the browser.

## What It Does

- Accepts a narrative through a web form
- Segments the narrative into scenes with spaCy
- Enhances each scene into a richer image prompt
- Uses Ollama when available, or a built-in fallback prompt engine when it is not
- Generates storyboard images with Stable Diffusion
- Renders the final storyboard with FastAPI and Jinja templates

## Stack

- Backend: FastAPI
- Templates: Jinja2
- NLP: spaCy with `en_core_web_sm`
- Prompt refinement: Ollama optional, keyword fallback built in
- Image generation: Hugging Face `diffusers` + PyTorch
- Frontend: HTML, CSS, vanilla JavaScript

## Project Structure

```text
|-- main.py
|-- text_processor.py
|-- image_generator.py
|-- requirements.txt
|-- README.md
|-- PROGRESS.md
|-- DEVELOPMENTAL_PLAN.md
|-- static/
|   |-- css/style.css
|   |-- js/app.js
|   `-- images/
|-- templates/
|   |-- base.html
|   |-- index.html
|   `-- storyboard.html
`-- tests/
    |-- test_phase_1_environment.py
    |-- test_phase_2_text_processing.py
    |-- test_phase_3_4_connectivity.py
    `-- test_phase_5_image_pipeline.py
```

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Download the spaCy model

```powershell
python -m spacy download en_core_web_sm
```

### 4. Optional: enable Ollama prompt enhancement

If Ollama is installed on your machine, you can enable local LLM prompt refinement:

```powershell
ollama serve
ollama pull llama3
```

If Ollama is not installed, the app automatically falls back to the built-in keyword prompt enhancer.

## Run the App

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Then open:

```text
http://localhost:8000
```

## How the Pipeline Works

1. A user submits a narrative in the browser.
2. `text_processor.py` segments it into scenes.
3. Each scene is enhanced into an image prompt.
4. `image_generator.py` generates an image for each prompt.
5. `main.py` renders the storyboard page with captions and images.

## Current Runtime Behavior

- Ollama is optional
- If the Ollama CLI is missing, the app shows fallback status in the UI
- Style presets are available through both the web form and `/api/styles`
- Generated images are stored under `static/images/`

## Testing

Run the full phased test suite:

```powershell
python -m unittest discover -s tests -v
```

The tests cover:

- Phase 1: environment and imports
- Phase 2: text segmentation and prompt enhancement
- Phase 3 and 4: FastAPI routes, template rendering, and connectivity
- Phase 5: image pipeline behavior with a mocked generator

## Notes

- CPU-only image generation is supported but slow
- Stable Diffusion weights may take time to download on first run
- The app is designed to stay usable even when Ollama is not installed

## Submission Documents

- `README.md`: project overview and setup
- `PROGRESS.md`: implementation progress log
- `DEVELOPMENTAL_PLAN.md`: architecture and planning document

## License

Hackathon submission project for Darwix Technologies Challenge 2.
