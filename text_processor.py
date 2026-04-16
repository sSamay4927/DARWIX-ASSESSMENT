"""
text_processor.py - Narrative Segmentation & Prompt Refinement

Subsystem 1: spaCy-based sentence boundary detection for robust text segmentation.
Subsystem 2: Optional Ollama-powered prompt enhancement for Stable Diffusion.
"""

import importlib.util
import re
import shutil

import spacy

# ---------------------------------------------------------------------------
# Load spaCy model once at module level
# ---------------------------------------------------------------------------
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    raise RuntimeError(
        "spaCy model not found. Run: python -m spacy download en_core_web_sm"
    )

# ---------------------------------------------------------------------------
# Style presets appended to every enhanced prompt for visual consistency
# ---------------------------------------------------------------------------
STYLE_PRESETS: dict[str, str] = {
    "cinematic": "cinematic lighting, dramatic composition, film grain, anamorphic lens flare, volumetric light",
    "photorealistic": "photorealistic, highly detailed, 8K, DSLR photograph, depth of field, sharp focus",
    "watercolor": "watercolor painting, soft washes, paper texture, artistic, delicate brush strokes, muted palette",
    "cyberpunk": "cyberpunk aesthetic, neon lights, rain-soaked streets, futuristic city, dark atmosphere, glowing signs",
    "comic_book": "comic book art style, bold outlines, halftone dots, vibrant saturated colors, dynamic panel composition",
    "studio_ghibli": "Studio Ghibli anime style, lush scenery, whimsical atmosphere, hand-drawn feel, soft pastel colors",
}

DEFAULT_STYLE = "cinematic"

# ---------------------------------------------------------------------------
# Negative prompt used globally to avoid common SD artifacts
# ---------------------------------------------------------------------------
NEGATIVE_PROMPT = (
    "blurry, low quality, deformed, watermark, text, signature, "
    "bad anatomy, extra limbs, cropped, worst quality, jpeg artifacts, "
    "out of frame, duplicate, morbid, mutilated, poorly drawn face"
)

# ---------------------------------------------------------------------------
# Ollama configuration for optional LLM-powered prompt refinement
# ---------------------------------------------------------------------------
OLLAMA_MODEL = "llama3"

OLLAMA_SYSTEM_PROMPT = """You are an expert AI image prompt engineer specializing in Stable Diffusion.

Given a sentence from a narrative, transform it into a highly detailed, visually descriptive image generation prompt.

Rules:
1. Describe the SCENE visually - subjects, environment, lighting, mood, colors.
2. Include artistic style keywords appropriate for the scene.
3. Add quality boosters: "highly detailed, professional, masterpiece".
4. Keep the prompt under 75 tokens (CLIP limit for SD 1.5).
5. Do NOT include any explanation - return ONLY the prompt text.
6. Append the following style modifier to the end: {style}

Output format: Return ONLY the enhanced prompt string, nothing else."""


def get_prompt_engine_status() -> dict[str, str | bool]:
    """Report whether Ollama-based prompt refinement is available."""
    has_python_client = importlib.util.find_spec("ollama") is not None
    has_ollama_command = shutil.which("ollama") is not None

    if has_python_client and has_ollama_command:
        return {
            "available": True,
            "engine": "ollama",
            "label": f"Ollama ({OLLAMA_MODEL})",
            "message": "Local Ollama prompt refinement is available if the model is installed.",
        }

    if has_python_client and not has_ollama_command:
        return {
            "available": False,
            "engine": "fallback",
            "label": "Keyword Fallback",
            "message": "Ollama Python package is installed, but the Ollama app / CLI is not available. Using keyword-based prompt enhancement.",
        }

    return {
        "available": False,
        "engine": "fallback",
        "label": "Keyword Fallback",
        "message": "Ollama is not installed. Using keyword-based prompt enhancement.",
    }


# ---------------------------------------------------------------------------
# Subsystem 1: Text Segmentation
# ---------------------------------------------------------------------------
def segment_text(text: str, min_segments: int = 3) -> list[str]:
    """
    Split narrative text into logical sentences using spaCy NLP.

    If spaCy produces fewer than `min_segments` sentences,
    fall back to clause-level splitting on commas and semicolons.
    """
    text = text.strip()
    if not text:
        return []

    doc = nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]

    if len(sentences) < min_segments:
        expanded = []
        for sent in sentences:
            clauses = re.split(r"[;,]\s+", sent)
            clauses = [c.strip() for c in clauses if len(c.strip()) > 15]
            if len(clauses) > 1:
                cleaned_clauses = []
                for clause in clauses:
                    normalized = re.sub(r"^(and|but|or)\s+", "", clause, flags=re.IGNORECASE)
                    if normalized:
                        cleaned_clauses.append(normalized[0].upper() + normalized[1:])
                expanded.extend(cleaned_clauses)
            else:
                expanded.append(sent)
        sentences = expanded if len(expanded) >= min_segments else sentences

    return sentences


# ---------------------------------------------------------------------------
# Subsystem 2: Intelligent Prompt Enhancement
# ---------------------------------------------------------------------------
def _enhance_with_ollama(sentence: str, style: str) -> str:
    """Use a local Ollama model to enhance the sentence into an SD prompt."""
    import ollama

    style_keywords = STYLE_PRESETS.get(style, STYLE_PRESETS[DEFAULT_STYLE])
    system_prompt = OLLAMA_SYSTEM_PROMPT.replace("{style}", style_keywords)

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": sentence},
        ],
    )
    enhanced = response["message"]["content"].strip()
    enhanced = enhanced.strip('"').strip("'")
    return enhanced


def _enhance_with_fallback(sentence: str, style: str) -> str:
    """Build a structured prompt without using an LLM."""
    style_keywords = STYLE_PRESETS.get(style, STYLE_PRESETS[DEFAULT_STYLE])
    scene_modifiers = []
    lower = sentence.lower()

    if any(w in lower for w in ["happy", "joy", "success", "triumph", "celebrat", "win", "grew", "increase"]):
        scene_modifiers.append("warm golden lighting, triumphant atmosphere, bright and hopeful")
    elif any(w in lower for w in ["struggle", "challenge", "difficult", "problem", "fail", "declin"]):
        scene_modifiers.append("dramatic moody lighting, tense atmosphere, cool blue tones")
    elif any(w in lower for w in ["transform", "change", "adopt", "implement", "automat", "innovate"]):
        scene_modifiers.append("futuristic glow, transformation scene, dynamic energy, innovation")
    elif any(w in lower for w in ["team", "collaborat", "together", "partner"]):
        scene_modifiers.append("collaborative workspace, warm ambient lighting, teamwork")
    else:
        scene_modifiers.append("professional setting, balanced lighting, clean composition")

    if any(w in lower for w in ["office", "business", "company", "corporate", "work"]):
        scene_modifiers.append("modern corporate office environment")
    elif any(w in lower for w in ["tech", "ai", "platform", "software", "digital", "data"]):
        scene_modifiers.append("high-tech digital environment with holographic displays")
    elif any(w in lower for w in ["customer", "client", "user", "people"]):
        scene_modifiers.append("diverse professionals in a modern setting")

    modifier_str = ", ".join(scene_modifiers)

    return (
        f"A vivid scene depicting: {sentence} "
        f"{modifier_str}, "
        f"{style_keywords}, "
        f"highly detailed, professional quality, masterpiece"
    )


def enhance_prompt(sentence: str, style: str = DEFAULT_STYLE) -> str:
    """
    Enhance a narrative sentence into a Stable Diffusion prompt.

    Try Ollama first and fall back to keyword-based enhancement when unavailable.
    """
    status = get_prompt_engine_status()
    if not status["available"]:
        return _enhance_with_fallback(sentence, style)

    try:
        return _enhance_with_ollama(sentence, style)
    except Exception:
        return _enhance_with_fallback(sentence, style)


# ---------------------------------------------------------------------------
# Convenience: Process full narrative
# ---------------------------------------------------------------------------
def process_narrative(text: str, style: str = DEFAULT_STYLE) -> list[dict]:
    """Full pipeline: segment text -> enhance each sentence into a prompt."""
    sentences = segment_text(text)
    results = []
    for sent in sentences:
        prompt = enhance_prompt(sent, style)
        results.append({"sentence": sent, "prompt": prompt})
    return results


# ---------------------------------------------------------------------------
# Module self-test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    sample = (
        "Acme Corp was struggling with declining customer engagement. "
        "Their sales team spent hours creating personalized pitch decks manually. "
        "After adopting our AI-powered platform, they automated their entire content creation workflow. "
        "Within three months, Acme Corp saw a 200% increase in customer engagement and cut pitch preparation time by 80%."
    )

    print("=" * 70)
    print("TEXT SEGMENTATION TEST")
    print("=" * 70)
    segments = segment_text(sample)
    for i, seg in enumerate(segments, 1):
        print(f"  [{i}] {seg}")

    print()
    print("=" * 70)
    print("PROMPT ENHANCEMENT TEST (style: cinematic)")
    print("=" * 70)
    for i, seg in enumerate(segments, 1):
        enhanced = enhance_prompt(seg, "cinematic")
        print(f"\n  [{i}] Original:  {seg}")
        print(f"      Enhanced: {enhanced}")
